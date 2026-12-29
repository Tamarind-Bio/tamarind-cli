"""Modal-style ``@tm.function`` decorator for running Python functions on Tamarind Custom Tools.

Usage::

    import tamarind as tm

    @tm.function(gpu="L4", memory="24Gi", packages=["gemmi>=0.6.5"])
    def score_pdb(pdb_text: str, cutoff: float = 8.0) -> dict:
        return {"len": len(pdb_text), "cutoff": cutoff}

    # Local execution (unchanged):
    score_pdb("ATOM ...", cutoff=6.0)

    # Single remote execution (POST /jobs + wait + read /app/out/result.json):
    res = score_pdb.remote("ATOM ...", cutoff=6.0)

    # Parallel fan-out (single POST /batch + wait + collect in input order):
    results = list(score_pdb.map([{"pdb_text": p} for p in pdbs]))
"""

from __future__ import annotations

import inspect
import json
import os
import re
import shutil
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Generic, Iterable, Sequence, TypeVar

import httpx

from tamarind import jobs as jobs_helpers
from tamarind import rest
from tamarind.custom_tools.client import Tamarind
from tamarind.errors import NotFoundError, TamarindError, ValidationError
from tamarind._image import Image

T = TypeVar("T")

_RUNNER_SHIM = '''"""Auto-generated Tamarind @tm.function runtime shim."""
from __future__ import annotations

import importlib
import importlib.util
import json
import os
import sys
import traceback
import types
from pathlib import Path

sys.path.insert(0, "/app")


def _install_tamarind_shim() -> None:
    """Provide a no-op ``tamarind`` module when the SDK is not installed in the image."""
    if "tamarind" in sys.modules or importlib.util.find_spec("tamarind") is not None:
        return

    class _ChainShim:
        def __getattr__(self, _name: str):
            def _method(*_a, **_kw):
                return self

            return _method

        def __call__(self, *_a, **_kw):
            return self

    class _TamarindShim(types.ModuleType):
        Image = _ChainShim()

        @staticmethod
        def function(*_a, **_kw):
            def _dec(fn):
                return fn

            return _dec

        def __getattr__(self, _name: str):
            return _ChainShim()

    sys.modules["tamarind"] = _TamarindShim("tamarind")


def _main() -> None:
    out_dir = Path("/app/out")
    out_dir.mkdir(parents=True, exist_ok=True)
    result_path = out_dir / "result.json"

    raw_payload = os.environ.get("payload_json", "{}")
    payload = json.loads(raw_payload)
    args = payload.get("args", [])
    kwargs = payload.get("kwargs", {})

    module_name = os.environ["TAMARIND_FN_MODULE"]
    fn_name = os.environ["TAMARIND_FN_NAME"]

    try:
        _install_tamarind_shim()
        mod = importlib.import_module(module_name)
        target = getattr(mod, fn_name)
        # Unwrap RemoteFunction if decorated in the module
        raw_fn = getattr(target, "_fn", target)
        value = raw_fn(*args, **kwargs)
        result_path.write_text(json.dumps({"ok": True, "value": value}), encoding="utf-8")
    except Exception as exc:
        result_path.write_text(
            json.dumps(
                {
                    "ok": False,
                    "errorType": type(exc).__name__,
                    "error": str(exc),
                    "traceback": traceback.format_exc(),
                }
            ),
            encoding="utf-8",
        )
        raise


if __name__ == "__main__":
    _main()
'''


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug or not slug[0].isalnum():
        slug = f"fn-{slug}" if slug else "fn-tool"
    return slug[:63].rstrip("-")


def _render_dockerfile(
    *,
    python: str,
    base_image: str | None,
    packages: Sequence[str],
    apt_packages: Sequence[str],
) -> str:
    lines: list[str] = []
    if base_image:
        lines.append(f"FROM {base_image}")
    else:
        lines.append(f"FROM python:{python}-slim")

    if apt_packages:
        pkgs = " ".join(apt_packages)
        lines.append(
            f"RUN apt-get update && apt-get install -y --no-install-recommends {pkgs} "
            "&& rm -rf /var/lib/apt/lists/*"
        )

    if packages:
        quoted = " ".join(json.dumps(p) for p in packages)
        if base_image and "pytorch/pytorch" in base_image:
            lines.append("ENV PIP_BREAK_SYSTEM_PACKAGES=1 PIP_CONSTRAINT=/opt/torch.txt")
            lines.append(
                f'RUN echo "torch==$PYTORCH_VERSION" > /opt/torch.txt && '
                f"pip install --no-cache-dir {quoted}"
            )
        else:
            lines.append(f"RUN pip install --no-cache-dir {quoted}")

    lines.extend(["WORKDIR /app", "COPY . .", "RUN chmod +x run.sh", 'CMD ["bash", "run.sh"]'])
    return "\n".join(lines) + "\n"


def _render_config(
    *,
    tool_name: str,
    display_name: str,
    gpu: str,
    gpu_count: int,
    memory: str,
    cpu: int,
    disk_gi: int | None,
    timeout_seconds: int,
    allowed_hosts: Sequence[str],
    module_name: str,
    fn_name: str,
) -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "name": tool_name,
        "displayName": display_name,
        "description": f"Auto-generated Tamarind @tm.function tool for {module_name}:{fn_name}",
        "gpuType": gpu,
        "cpu": cpu,
        "memory": memory,
        "maxRuntimeSeconds": timeout_seconds,
        "envVars": {
            "TAMARIND_FN_MODULE": module_name,
            "TAMARIND_FN_NAME": fn_name,
        },
        "inputs": [
            {
                "name": "payload_json",
                "type": "text",
                "required": True,
                "default": "{}",
                "description": "JSON-serialized {args, kwargs} invocation payload.",
            }
        ],
    }
    if gpu_count > 1:
        cfg["gpuCount"] = gpu_count
    if disk_gi is not None:
        cfg["diskGi"] = disk_gi
    if allowed_hosts:
        cfg["network"] = {"allowedHosts": list(allowed_hosts)}
    return cfg


def _download_result_json(client: Tamarind, job_name: str) -> Any:
    """Fetch and deserialize /app/out/result.json for a completed job."""
    url_resp = rest.get_result(client._http, job_name=job_name, file_name="result.json")
    url = url_resp if isinstance(url_resp, str) else url_resp.get("downloadUrl") or url_resp.get("url")
    if not url:
        raise TamarindError(f"Could not resolve result.json download URL for job {job_name!r}: {url_resp}")
    resp = httpx.get(str(url), timeout=60.0, follow_redirects=True)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, dict) and data.get("ok") is False:
        err_type = data.get("errorType", "RemoteError")
        err_msg = data.get("error", "Remote function failed")
        tb = data.get("traceback", "")
        raise TamarindError(f"{err_type}: {err_msg}", detail=tb or None)
    return data.get("value") if isinstance(data, dict) else data


@dataclass
class RemoteFunction(Generic[T]):
    """Callable wrapper returned by ``@tm.function(...)``."""

    _fn: Callable[..., T]
    name: str
    gpu: str = "None"
    gpu_count: int = 1
    memory: str = "8Gi"
    cpu: int = 2
    disk_gi: int | None = None
    image: Image | None = None
    python: str = "3.12"
    base_image: str | None = None
    packages: tuple[str, ...] = ()
    apt_packages: tuple[str, ...] = ()
    include: tuple[Path, ...] = ()
    allowed_hosts: tuple[str, ...] = ()
    timeout_seconds: int = 1800
    auto_deploy: bool = True
    _deployed_version: str | None = field(default=None, init=False, repr=False)

    def __call__(self, *args: Any, **kwargs: Any) -> T:
        """Run locally unchanged."""
        return self._fn(*args, **kwargs)

    def materialize(self, dest: str | Path) -> Path:
        """Write Dockerfile, config.json, run.sh, shim, and source files into ``dest``."""
        out = Path(dest)
        out.mkdir(parents=True, exist_ok=True)
        src_file = Path(inspect.getsourcefile(self._fn) or "").resolve()
        if not src_file.is_file():
            raise ValidationError(
                f"@tm.function {self._fn.__name__!r} must be defined in a .py file on disk."
            )
        module_name = src_file.stem
        shutil.copy2(src_file, out / src_file.name)

        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".git")
        all_includes = (*self.include, *(self.image.local_sources if self.image is not None else ()))
        for inc in all_includes:
            inc_path = inc.resolve()
            if not inc_path.exists():
                raise ValidationError(f"include path does not exist: {inc}")
            target = out / inc_path.name
            if target.exists():
                continue
            if inc_path.is_dir():
                shutil.copytree(inc_path, target, ignore=ignore)
            else:
                shutil.copy2(inc_path, target)

        (out / "_tm_runner.py").write_text(_RUNNER_SHIM, encoding="utf-8")
        (out / "run.sh").write_text(
            "#!/bin/bash\nset -euo pipefail\nmkdir -p /app/out\npython3 /app/_tm_runner.py\n",
            encoding="utf-8",
        )
        dockerfile_text = (
            self.image.to_dockerfile()
            if self.image is not None
            else _render_dockerfile(
                python=self.python,
                base_image=self.base_image,
                packages=self.packages,
                apt_packages=self.apt_packages,
            )
        )
        (out / "Dockerfile").write_text(dockerfile_text, encoding="utf-8")
        cfg = _render_config(
            tool_name=self.name,
            display_name=f"Function: {self._fn.__name__}",
            gpu=self.gpu,
            gpu_count=self.gpu_count,
            memory=self.memory,
            cpu=self.cpu,
            disk_gi=self.disk_gi,
            timeout_seconds=self.timeout_seconds,
            allowed_hosts=self.allowed_hosts,
            module_name=module_name,
            fn_name=self._fn.__name__,
        )
        (out / "config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        return out

    def deploy(
        self,
        *,
        client: Tamarind | None = None,
        wait: bool = True,
        publish: bool = True,
        timeout: float = 1800.0,
        poll_interval: float = 2.0,
    ) -> Any:
        """Create/build/publish the backing Custom Tool (uses reuse_image when Dockerfile is unchanged)."""
        owns_client = client is None
        sdk = client or Tamarind()
        try:
            with tempfile.TemporaryDirectory(prefix=f"tm_fn_{self.name}_") as td:
                folder = self.materialize(td)
                try:
                    tool = sdk.custom_tools.get(self.name)
                except NotFoundError:
                    tool = sdk.custom_tools.create(self.name, display_name=f"Function: {self._fn.__name__}")
                res = tool.build(folder)
                version = res.version
                if wait or publish:
                    version = version.monitor(timeout=timeout, interval=poll_interval)
                if publish:
                    version.publish()
                self._deployed_version = version.version
                return version
        finally:
            if owns_client:
                sdk.close()

    def _ensure_deployed(self, sdk: Tamarind) -> None:
        if self._deployed_version is None and self.auto_deploy:
            self.deploy(client=sdk, wait=True, publish=True)

    def _encode_call(self, args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
        # Validate arguments against the Python signature locally before spending compute.
        bound = inspect.signature(self._fn).bind(*args, **kwargs)
        bound.apply_defaults()
        return json.dumps({"args": [], "kwargs": dict(bound.arguments)})

    def remote(
        self,
        *args: Any,
        _client: Tamarind | None = None,
        _job_name: str | None = None,
        _timeout: float = 1800.0,
        _poll_interval: float = 5.0,
        **kwargs: Any,
    ) -> T:
        """Execute this function remotely via ``POST /jobs`` and return its JSON-deserialized result."""
        payload_json = self._encode_call(args, kwargs)
        job_name = _job_name or f"{self.name}-{uuid.uuid4().hex[:10]}"
        owns_client = _client is None
        sdk = _client or Tamarind()
        try:
            self._ensure_deployed(sdk)
            rest.submit_job(
                sdk._http,
                job_name=job_name,
                job_type=self.name,
                settings={"payload_json": payload_json},
            )
            final = jobs_helpers.wait_for_job(
                sdk._http,
                name=job_name,
                timeout=_timeout,
                poll_interval=_poll_interval,
            )
            status = jobs_helpers.job_status(final)
            if not jobs_helpers.is_success(status):
                raise TamarindError(f"Remote function {self.name!r} job {job_name!r} ended with status {status!r}")
            return _download_result_json(sdk, job_name)
        finally:
            if owns_client:
                sdk.close()

    def map(
        self,
        items: Iterable[Any],
        *,
        client: Tamarind | None = None,
        batch_name: str | None = None,
        timeout: float = 3600.0,
        poll_interval: float = 5.0,
        return_exceptions: bool = False,
    ) -> list[Any]:
        """Fan out across ``items`` using a single ``POST /batch`` job and return results in input order.

        Each item may be a ``dict`` of keyword arguments, a ``tuple`` of positional arguments,
        or a single positional argument.
        """
        item_list = list(items)
        if not item_list:
            return []

        bname = batch_name or f"{self.name}-map-{uuid.uuid4().hex[:8]}"
        job_names: list[str] = []
        settings_list: list[dict[str, Any]] = []
        for idx, item in enumerate(item_list):
            if isinstance(item, dict):
                payload = self._encode_call((), item)
            elif isinstance(item, tuple):
                payload = self._encode_call(item, {})
            else:
                payload = self._encode_call((item,), {})
            job_names.append(f"{bname}-{idx:04d}")
            settings_list.append({"payload_json": payload})

        owns_client = client is None
        sdk = client or Tamarind()
        try:
            self._ensure_deployed(sdk)
            rest.submit_batch(
                sdk._http,
                batch_name=bname,
                job_type=self.name,
                settings=settings_list,
                job_names=job_names,
            )
            import time

            deadline = time.monotonic() + timeout
            final_by_name: dict[str, dict[str, Any]] = {}
            while len(final_by_name) < len(job_names):
                try:
                    batch_resp = rest.get_jobs(sdk._http, batch=bname)
                except NotFoundError:
                    batch_resp = {}
                jobs_list = batch_resp.get("jobs", []) if isinstance(batch_resp, dict) else []
                for job in jobs_list:
                    if not isinstance(job, dict):
                        continue
                    jn = job.get("JobName") or job.get("jobName") or job.get("name")
                    if jn not in job_names:
                        continue
                    status = jobs_helpers.job_status(job)
                    if jobs_helpers.is_terminal(status):
                        final_by_name[jn] = job
                if len(final_by_name) >= len(job_names):
                    break
                if time.monotonic() >= deadline:
                    missing = [jn for jn in job_names if jn not in final_by_name]
                    raise TamarindError(
                        f"Timed out waiting for batch {bname!r}; unfinished subjobs: {missing[:5]}"
                    )
                time.sleep(poll_interval)

            results: list[Any] = []
            for jname in job_names:
                try:
                    final = final_by_name[jname]
                    status = jobs_helpers.job_status(final)
                    if not jobs_helpers.is_success(status):
                        raise TamarindError(
                            f"Batch subjob {jname!r} for {self.name!r} ended with status {status!r}"
                        )
                    results.append(_download_result_json(sdk, jname))
                except Exception as exc:
                    if return_exceptions:
                        results.append(exc)
                    else:
                        raise
            return results
        finally:
            if owns_client:
                sdk.close()


def function(
    *,
    name: str | None = None,
    gpu: str = "None",
    gpu_count: int = 1,
    memory: str = "8Gi",
    cpu: int = 2,
    disk_gi: int | None = None,
    image: Image | None = None,
    python: str = "3.12",
    base_image: str | None = None,
    packages: Sequence[str] = (),
    apt_packages: Sequence[str] = (),
    include: Sequence[str | Path] = (),
    allowed_hosts: Sequence[str] = (),
    timeout_seconds: int = 1800,
    auto_deploy: bool = True,
) -> Callable[[Callable[..., T]], RemoteFunction[T]]:
    """Decorate a Python function to run remotely on Tamarind via ``.remote()`` and ``.map()``."""

    def _decorator(fn: Callable[..., T]) -> RemoteFunction[T]:
        tool_name = name or _slugify(fn.__name__)
        return RemoteFunction(
            _fn=fn,
            name=tool_name,
            gpu=gpu,
            gpu_count=gpu_count,
            memory=memory,
            cpu=cpu,
            disk_gi=disk_gi,
            image=image,
            python=python,
            base_image=base_image,
            packages=tuple(packages),
            apt_packages=tuple(apt_packages),
            include=tuple(Path(p) for p in include),
            allowed_hosts=tuple(allowed_hosts),
            timeout_seconds=timeout_seconds,
            auto_deploy=auto_deploy,
        )

    return _decorator
