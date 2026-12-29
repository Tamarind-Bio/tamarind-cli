"""Typed wrappers over the Tamarind REST API (the job/file surface).

Every function here maps onto an operation in ``openapi-mcp.yaml`` — the same
server contract used by the Tamarind MCP surface. Keeping this mapping thin and
free of business logic reduces drift; contract tests and coordinated releases
remain necessary. Discovery/catalog calls live in :mod:`tamarind.catalog`.
"""

from __future__ import annotations

from typing import Any

from . import attribution
from .errors import APIError, UsageError
from .http import HTTPClient

# Query params that the API expects as the literal string "true" rather than a
# JSON boolean.
_TRUE = "true"

# Stamped onto every job this package creates so the backend can attribute usage by origin.
# `attribution.channel()` is "cli" when run as the `tamarind` command and "sdk" when imported
# as a library, so the two are distinguishable in reporting (the MCP server sends "mcp").
# Validation calls are NOT tagged — they don't create a job.


def submit_job(
    client: HTTPClient,
    *,
    job_name: str,
    job_type: str,
    settings: dict[str, Any],
    low_priority: bool = False,
) -> Any:
    """POST /submit-job — submit a single job. Body: {jobName, type, settings, jobSource}.

    ``low_priority`` asks for the low-priority tier: 20% off, no completion guarantee, and a job
    not started within 7 days stops with no charge. The server answers 422 if it can't honour it.
    """
    body: dict[str, Any] = {
        "jobName": job_name,
        "type": job_type,
        "settings": settings,
        "jobSource": attribution.channel(),
    }
    if low_priority:
        body["lowPriority"] = True
    return client.post_json("submit-job", json=body)


def validate_job(
    client: HTTPClient, *, job_name: str, job_type: str, settings: dict[str, Any]
) -> dict:
    """POST /validate-job — returns {valid, normalized?, error?} (HTTP 200 either way)."""
    return client.post_json(
        "validate-job",
        json={"jobName": job_name, "type": job_type, "settings": settings},
    )


# How many settings rows /validate-job accepts in ONE request, and how many bytes.
# Both bounds are the server's, and with large payloads the byte bound binds first:
# over ~4.5 MB the platform answers a bare 413 with no JSON body at all, ahead of the
# endpoint, so there is nothing to parse and nothing to explain. 3.5 MB leaves room
# for the envelope and the jobNames array alongside the rows.
VALIDATE_BATCH_MAX_ROWS = 1000
VALIDATE_BATCH_MAX_BYTES = 3_500_000


def validate_jobs(
    client: HTTPClient,
    *,
    job_type: str,
    settings: list[dict[str, Any]],
    job_names: list[str] | None = None,
) -> dict:
    """POST /validate-job with an ARRAY — one verdict per row, in ONE request.

    Every row is validated; nothing is sampled. What batching removes is the
    per-request cost, not the checking.

    Two response shapes, and they must be told apart by whether ``results`` is
    PRESENT, not by ``valid``:
      - ``{valid, count, valid_count, results: [{index, valid, ...}]}`` — the rows
        were judged and ``index`` is the row's position in ``settings``.
      - ``{valid: false, error}`` with NO ``results`` — the whole request was
        refused (out of quota, over the row cap, a bad ``jobNames``).
    """
    body: dict[str, Any] = {"type": job_type, "settings": settings}
    if job_names is not None:
        body["jobNames"] = job_names
    return client.post_json("validate-job", json=body)


def submit_batch(
    client: HTTPClient,
    *,
    batch_name: str,
    job_type: str,
    settings: list[dict[str, Any]],
    job_names: list[str] | None = None,
    max_runtime_seconds: int | None = None,
    low_priority: bool = False,
) -> Any:
    """POST /submit-batch — submit many jobs as one batch. See ``submit_job`` for ``low_priority``."""
    body: dict[str, Any] = {
        "batchName": batch_name,
        "type": job_type,
        "settings": settings,
        "jobSource": attribution.channel(),
    }
    if job_names is not None:
        body["jobNames"] = job_names
    if max_runtime_seconds is not None:
        body["maxRuntimeSeconds"] = max_runtime_seconds
    if low_priority:
        body["lowPriority"] = True
    return client.post_json("submit-batch", json=body)


def get_jobs(
    client: HTTPClient,
    *,
    job_name: str | None = None,
    batch: str | None = None,
    start_key: str | None = None,
    limit: int | None = None,
    organization: bool = False,
    include_subjobs: bool = False,
    job_email: str | None = None,
    timeout: float | None = None,
    kind: str | None = None,
    status: str | list[str] | None = None,
    tool: str | None = None,
    search: str | None = None,
) -> Any:
    """GET /jobs — list jobs, or fetch one when ``job_name`` is given.

    ``kind`` (job, batch, pipeline), ``status`` (one or a list), ``tool`` and ``search``
    are v1-only filters: honoured when v1 is on for the key, and otherwise raise
    ``V1NotEnabledError`` without sending anything.
    """
    v1_filters = {"kind": kind, "status": status, "tool": tool, "search": search}
    v1_filters = {key: value for key, value in v1_filters.items() if value is not None}
    if v1_filters:
        passed = ", ".join(f"{key}=" for key in v1_filters)
        client.require_v1(f"jobs.list({passed})")
    params = {
        "jobName": job_name,
        "batch": batch,
        "startKey": start_key,
        "limit": limit,
        "organization": _TRUE if organization else None,
        "includeSubjobs": _TRUE if include_subjobs else None,
        "jobEmail": job_email,
        **v1_filters,
    }
    return client.get_json("jobs", params=params, timeout=timeout, v1_only=bool(v1_filters))


def check_result_choice(
    client: HTTPClient,
    *,
    file_name: str | None,
    pdbs_only: bool | None,
    paths: list[str] | None,
    glob: str | None,
) -> None:
    """``paths`` and ``glob`` are v1's (getJobResults): one or the other, without
    ``file_name`` or ``pdbs_only``, and only when v1 is on for the key. Checked before
    anything is sent."""
    if paths is None and glob is None:
        return
    if paths is not None and glob is not None:
        raise UsageError("Results take paths or glob, not both.")
    if file_name is not None or pdbs_only:
        raise UsageError("Results take paths or glob without file_name or pdbs_only.")
    client.require_v1("A results request with paths or glob")


def get_result(
    client: HTTPClient,
    *,
    job_name: str,
    job_email: str | None = None,
    file_name: str | None = None,
    pdbs_only: bool | None = None,
    paths: list[str] | None = None,
    glob: str | None = None,
) -> Any:
    """POST /result — returns an S3 presigned URL (string) for the result bundle.

    ``paths`` and ``glob`` are v1's (getJobResults; see :func:`check_result_choice`)."""
    check_result_choice(client, file_name=file_name, pdbs_only=pdbs_only, paths=paths, glob=glob)
    body: dict[str, Any] = {"jobName": job_name}
    if job_email is not None:
        body["jobEmail"] = job_email
    if file_name is not None:
        body["fileName"] = file_name
    if pdbs_only is not None:
        body["pdbsOnly"] = pdbs_only
    if paths is not None:
        body["paths"] = list(paths)
    if glob is not None:
        body["glob"] = glob
    return client.post_json("result", json=body, v1_only=paths is not None or glob is not None)


def upload_file_url(
    client: HTTPClient,
    *,
    filename: str,
    content_type: str = "application/octet-stream",
    size_bytes: int | None = None,
) -> dict:
    """POST /getPresignedUploadUrl — returns {uploadUrl, headUrl, key, bucket}.

    PUT the file bytes directly to ``uploadUrl`` with a matching ``Content-Type``
    header (the presigned signature covers the content type). This uploads
    straight to S3, bypassing the API's request-body size limit. With v1 on for the
    key and ``size_bytes`` given, the link is v1's (uploadFile) for a file of exactly
    that many bytes, and the answer is ``{uploadUrl, key}``: v1 has no ``headUrl`` or
    ``bucket``. Without ``size_bytes`` the link is classic's, which takes any size.
    """
    from ._v1 import signed_upload

    routed = signed_upload.upload_url(client, filename, content_type, size_bytes)
    if routed is not None:
        return routed
    return client.post_json(
        "getPresignedUploadUrl", json={"filename": filename, "contentType": content_type}
    )


def cancel_job(
    client: HTTPClient, *, job_name: str | None = None, job_id: str | None = None
) -> dict:
    """POST /cancelJob — soft-stop a queued/running job (preserves the row)."""
    body: dict[str, Any] = {}
    if job_name is not None:
        body["jobName"] = job_name
    if job_id is not None:
        body["jobId"] = job_id
    return client.post_json("cancelJob", json=body)


def cancel_batch(client: HTTPClient, *, batch_name: str) -> dict:
    """POST /cancelBatch — soft-stop every job in a batch or pipeline."""
    return client.post_json("cancelBatch", json={"batchName": batch_name})


def delete_job(client: HTTPClient, *, job_name: str) -> Any:
    """DELETE /delete-job — delete a job (and subjobs, for batches); its outputs are kept.

    The endpoint may return a bare string (not JSON), so parse defensively.
    """
    return client.delete_json("delete-job", json={"jobName": job_name})


def delete_file(
    client: HTTPClient, *, file_path: str | None = None, folder: str | None = None
) -> Any:
    """Delete a file, or every file under a folder.

    The API expects DELETE (a GET returns 405 "Use DELETE or POST"); some older
    deployments may still want GET, so fall back on a 405.
    """
    params = {"filePath": file_path, "folder": folder}
    try:
        return client.delete_json("delete-file", params=params)
    except APIError as exc:
        if getattr(exc, "status_code", None) == 405:
            return client.get_json("delete-file", params=params)
        raise


def get_files(
    client: HTTPClient,
    *,
    limit: int | None = None,
    offset: int | None = None,
    types: str | None = None,
    search: str | None = None,
    folder: str | None = None,
    include_folders: bool = False,
    include_all: bool = False,
    include_metadata: bool = False,
) -> Any:
    """GET /files — list files in the workspace, with filtering/pagination."""
    params = {
        "limit": limit,
        "offset": offset,
        "types": types,
        "search": search,
        "folder": folder,
        "includeFolders": _TRUE if include_folders else None,
        "includeAll": _TRUE if include_all else None,
        "includeMetadata": _TRUE if include_metadata else None,
    }
    return client.get_json("files", params=params)


def get_folders(
    client: HTTPClient,
    *,
    limit: int | None = None,
    offset: int | None = None,
    load_all: bool = False,
) -> Any:
    """GET /getFolders — list folders in the workspace."""
    params = {
        "limit": limit,
        "offset": offset,
        "loadAll": _TRUE if load_all else None,
    }
    return client.get_json("getFolders", params=params)
