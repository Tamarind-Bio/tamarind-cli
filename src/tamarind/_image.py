"""Modal-style ``tm.Image`` fluent builder that compiles deterministically to a Dockerfile.

Usage::

    import tamarind as tm

    image = (
        tm.Image.pytorch("2.14.1-cuda12.6-cudnn9-runtime")
        .apt_install("g++", "git")
        .pip_install("transformers>=4.46", "peft", "gemmi")
        .env({"HF_HUB_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false"})
    )

    @tm.function(image=image, gpu="L4", memory="24Gi")
    def score(seq: str) -> dict:
        ...
"""

from __future__ import annotations

import json
import shlex
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Sequence


@dataclass(frozen=True)
class Image:
    """Immutable, chainable container image specification compiling to a Dockerfile."""

    base: str
    steps: tuple[str, ...] = ()
    env_vars: tuple[tuple[str, str], ...] = ()
    local_sources: tuple[Path, ...] = ()
    is_pytorch_base: bool = False

    @classmethod
    def debian_slim(cls, python_version: str = "3.12") -> "Image":
        return cls(base=f"python:{python_version}-slim")

    @classmethod
    def pytorch(cls, tag: str = "2.14.1-cuda12.6-cudnn9-runtime") -> "Image":
        return cls(
            base=f"pytorch/pytorch:{tag}",
            env_vars=(
                ("PIP_BREAK_SYSTEM_PACKAGES", "1"),
                ("PIP_CONSTRAINT", "/opt/torch.txt"),
            ),
            steps=('RUN echo "torch==$PYTORCH_VERSION" > /opt/torch.txt',),
            is_pytorch_base=True,
        )

    @classmethod
    def from_registry(cls, image_ref: str) -> "Image":
        return cls(base=image_ref, is_pytorch_base="pytorch/pytorch" in image_ref)

    def apt_install(self, *packages: str) -> "Image":
        if not packages:
            return self
        quoted = " ".join(shlex.quote(p) for p in packages)
        cmd = (
            f"RUN apt-get update && apt-get install -y --no-install-recommends {quoted} "
            "&& rm -rf /var/lib/apt/lists/*"
        )
        return Image(
            base=self.base,
            steps=(*self.steps, cmd),
            env_vars=self.env_vars,
            local_sources=self.local_sources,
            is_pytorch_base=self.is_pytorch_base,
        )

    def pip_install(self, *packages: str, extra_args: Sequence[str] = ()) -> "Image":
        if not packages:
            return self
        args = " ".join(shlex.quote(a) for a in extra_args)
        quoted = " ".join(json.dumps(p) for p in packages)
        prefix = f"pip install --no-cache-dir {args} ".strip()
        cmd = f"RUN {prefix} {quoted}"
        return Image(
            base=self.base,
            steps=(*self.steps, cmd),
            env_vars=self.env_vars,
            local_sources=self.local_sources,
            is_pytorch_base=self.is_pytorch_base,
        )

    def uv_pip_install(self, *packages: str, extra_args: Sequence[str] = ()) -> "Image":
        if not packages:
            return self
        args = " ".join(shlex.quote(a) for a in extra_args)
        quoted = " ".join(json.dumps(p) for p in packages)
        cmd = (
            "RUN (command -v uv >/dev/null 2>&1 || pip install --no-cache-dir uv) && "
            f"uv pip install --system --no-cache {args} {quoted}".replace("  ", " ")
        )
        return Image(
            base=self.base,
            steps=(*self.steps, cmd),
            env_vars=self.env_vars,
            local_sources=self.local_sources,
            is_pytorch_base=self.is_pytorch_base,
        )

    def run_commands(self, *commands: str) -> "Image":
        if not commands:
            return self
        new_steps = tuple(f"RUN {c}" for c in commands if c.strip())
        return Image(
            base=self.base,
            steps=(*self.steps, *new_steps),
            env_vars=self.env_vars,
            local_sources=self.local_sources,
            is_pytorch_base=self.is_pytorch_base,
        )

    def env(self, vars_map: Mapping[str, str]) -> "Image":
        if not vars_map:
            return self
        merged = dict(self.env_vars)
        merged.update({str(k): str(v) for k, v in vars_map.items()})
        return Image(
            base=self.base,
            steps=self.steps,
            env_vars=tuple(merged.items()),
            local_sources=self.local_sources,
            is_pytorch_base=self.is_pytorch_base,
        )

    def add_local_dir(self, local_path: str | Path) -> "Image":
        return Image(
            base=self.base,
            steps=self.steps,
            env_vars=self.env_vars,
            local_sources=(*self.local_sources, Path(local_path)),
            is_pytorch_base=self.is_pytorch_base,
        )

    def to_dockerfile(self) -> str:
        lines: list[str] = [f"FROM {self.base}"]
        for k, v in self.env_vars:
            lines.append(f"ENV {k}={json.dumps(v)}")
        lines.extend(self.steps)
        lines.extend(["WORKDIR /app", "COPY . .", "RUN chmod +x run.sh", 'CMD ["bash", "run.sh"]'])
        return "\n".join(lines) + "\n"
