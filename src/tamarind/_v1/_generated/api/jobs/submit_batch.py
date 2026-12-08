from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.submit_file_batch_request import SubmitFileBatchRequest
from ...models.submit_inline_batch_request import SubmitInlineBatchRequest
from ...models.submitted_batch import SubmittedBatch
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: SubmitFileBatchRequest | SubmitInlineBatchRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/batch",
    }

    if isinstance(body, SubmitInlineBatchRequest):
        _kwargs["json"] = body.to_dict()
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | SubmittedBatch:
    if response.status_code == 202:
        response_202 = SubmittedBatch.from_dict(response.json())

        return response_202

    if response.status_code == 400:
        response_400 = Problem.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Problem.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = Problem.from_dict(response.json())

        return response_402

    if response.status_code == 403:
        response_403 = Problem.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = Problem.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = Problem.from_dict(response.json())

        return response_409

    if response.status_code == 413:
        response_413 = Problem.from_dict(response.json())

        return response_413

    if response.status_code == 422:
        response_422 = Problem.from_dict(response.json())

        return response_422

    if response.status_code == 429:
        response_429 = Problem.from_dict(response.json())

        return response_429

    if response.status_code == 500:
        response_500 = Problem.from_dict(response.json())

        return response_500

    if response.status_code == 503:
        response_503 = Problem.from_dict(response.json())

        return response_503

    response_default = Problem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Problem | SubmittedBatch]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: SubmitFileBatchRequest | SubmitInlineBatchRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SubmittedBatch]:
    """Submit a batch

     `submitJob` for a batch, at a path of its own: the same body, checks, `Idempotency-Key` and
    answer, 202 with `jobsCreated: false` and `Location: /jobs/batch_<id>`. Send `settings` as an
    array (one object per job), or a `source` file; `kind` is optional, and `batch` when sent. A
    body that isn't a batch is 422: `settings` as an object at `/settings`, or another `kind` at
    `/kind`. The same `Idempotency-Key` with the same body replays at either path.

    Read the batch with `getBatch` or `getJob`. Stopping, rerunning, continuing and deleting it,
    its files and its logs are under `/jobs/{jobId}`, and `listJobs?kind=batch` lists batches.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (SubmitFileBatchRequest | SubmitInlineBatchRequest): A batch. `submitBatch`,
            `submitJob` and `estimateJob` take either form; `validateJob` takes an inline batch only
            (a `source` there is 422 `not_supported` at `/source`). Send exactly one of `settings` (an
            array, one object per job) or `source`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SubmittedBatch]
    """

    kwargs = _get_kwargs(
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: SubmitFileBatchRequest | SubmitInlineBatchRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SubmittedBatch | None:
    """Submit a batch

     `submitJob` for a batch, at a path of its own: the same body, checks, `Idempotency-Key` and
    answer, 202 with `jobsCreated: false` and `Location: /jobs/batch_<id>`. Send `settings` as an
    array (one object per job), or a `source` file; `kind` is optional, and `batch` when sent. A
    body that isn't a batch is 422: `settings` as an object at `/settings`, or another `kind` at
    `/kind`. The same `Idempotency-Key` with the same body replays at either path.

    Read the batch with `getBatch` or `getJob`. Stopping, rerunning, continuing and deleting it,
    its files and its logs are under `/jobs/{jobId}`, and `listJobs?kind=batch` lists batches.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (SubmitFileBatchRequest | SubmitInlineBatchRequest): A batch. `submitBatch`,
            `submitJob` and `estimateJob` take either form; `validateJob` takes an inline batch only
            (a `source` there is 422 `not_supported` at `/source`). Send exactly one of `settings` (an
            array, one object per job) or `source`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SubmittedBatch
    """

    return sync_detailed(
        client=client,
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: SubmitFileBatchRequest | SubmitInlineBatchRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SubmittedBatch]:
    """Submit a batch

     `submitJob` for a batch, at a path of its own: the same body, checks, `Idempotency-Key` and
    answer, 202 with `jobsCreated: false` and `Location: /jobs/batch_<id>`. Send `settings` as an
    array (one object per job), or a `source` file; `kind` is optional, and `batch` when sent. A
    body that isn't a batch is 422: `settings` as an object at `/settings`, or another `kind` at
    `/kind`. The same `Idempotency-Key` with the same body replays at either path.

    Read the batch with `getBatch` or `getJob`. Stopping, rerunning, continuing and deleting it,
    its files and its logs are under `/jobs/{jobId}`, and `listJobs?kind=batch` lists batches.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (SubmitFileBatchRequest | SubmitInlineBatchRequest): A batch. `submitBatch`,
            `submitJob` and `estimateJob` take either form; `validateJob` takes an inline batch only
            (a `source` there is 422 `not_supported` at `/source`). Send exactly one of `settings` (an
            array, one object per job) or `source`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SubmittedBatch]
    """

    kwargs = _get_kwargs(
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: SubmitFileBatchRequest | SubmitInlineBatchRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SubmittedBatch | None:
    """Submit a batch

     `submitJob` for a batch, at a path of its own: the same body, checks, `Idempotency-Key` and
    answer, 202 with `jobsCreated: false` and `Location: /jobs/batch_<id>`. Send `settings` as an
    array (one object per job), or a `source` file; `kind` is optional, and `batch` when sent. A
    body that isn't a batch is 422: `settings` as an object at `/settings`, or another `kind` at
    `/kind`. The same `Idempotency-Key` with the same body replays at either path.

    Read the batch with `getBatch` or `getJob`. Stopping, rerunning, continuing and deleting it,
    its files and its logs are under `/jobs/{jobId}`, and `listJobs?kind=batch` lists batches.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (SubmitFileBatchRequest | SubmitInlineBatchRequest): A batch. `submitBatch`,
            `submitJob` and `estimateJob` take either form; `validateJob` takes an inline batch only
            (a `source` there is 422 `not_supported` at `/source`). Send exactly one of `settings` (an
            array, one object per job) or `source`.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SubmittedBatch
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            idempotency_key=idempotency_key,
            tamarind_version=tamarind_version,
        )
    ).parsed
