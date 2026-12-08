from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_updated import BenchmarkUpdated
from ...models.problem import Problem
from ...models.update_benchmark_request import UpdateBenchmarkRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: UpdateBenchmarkRequest,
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
        "url": "/benchmarks/update",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BenchmarkUpdated | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkUpdated.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Problem.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Problem.from_dict(response.json())

        return response_401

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

    if response.status_code == 503:
        response_503 = Problem.from_dict(response.json())

        return response_503

    response_default = Problem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[BenchmarkUpdated | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateBenchmarkRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkUpdated | Problem]:
    """Update Benchmark

     Change a benchmark (`benchmarkId` in the body) and launch what the change makes pending. The change
    applies to the latest version. With an `Idempotency-Key`, a retry with the same key re-applies the
    change and returns the launch the first request made instead of starting another. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (UpdateBenchmarkRequest): Fields left out are unchanged.
            `models`/`evaluators`/`metrics` upsert by key; removal is `remove` only. Routing setup is
            validated here, not in recommendation responses. Set taskLabel, router, and
            routing.primaryMetric together when needed. Unrelated edits to older incomplete benchmarks
            remain allowed. Routing metadata changes do not launch compute. Setup warnings and
            routingResolution explain incomplete input bindings; eligibility does not guarantee
            attributable scores for a particular model version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkUpdated | Problem]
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
    body: UpdateBenchmarkRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkUpdated | Problem | None:
    """Update Benchmark

     Change a benchmark (`benchmarkId` in the body) and launch what the change makes pending. The change
    applies to the latest version. With an `Idempotency-Key`, a retry with the same key re-applies the
    change and returns the launch the first request made instead of starting another. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (UpdateBenchmarkRequest): Fields left out are unchanged.
            `models`/`evaluators`/`metrics` upsert by key; removal is `remove` only. Routing setup is
            validated here, not in recommendation responses. Set taskLabel, router, and
            routing.primaryMetric together when needed. Unrelated edits to older incomplete benchmarks
            remain allowed. Routing metadata changes do not launch compute. Setup warnings and
            routingResolution explain incomplete input bindings; eligibility does not guarantee
            attributable scores for a particular model version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkUpdated | Problem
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
    body: UpdateBenchmarkRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkUpdated | Problem]:
    """Update Benchmark

     Change a benchmark (`benchmarkId` in the body) and launch what the change makes pending. The change
    applies to the latest version. With an `Idempotency-Key`, a retry with the same key re-applies the
    change and returns the launch the first request made instead of starting another. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (UpdateBenchmarkRequest): Fields left out are unchanged.
            `models`/`evaluators`/`metrics` upsert by key; removal is `remove` only. Routing setup is
            validated here, not in recommendation responses. Set taskLabel, router, and
            routing.primaryMetric together when needed. Unrelated edits to older incomplete benchmarks
            remain allowed. Routing metadata changes do not launch compute. Setup warnings and
            routingResolution explain incomplete input bindings; eligibility does not guarantee
            attributable scores for a particular model version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkUpdated | Problem]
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
    body: UpdateBenchmarkRequest,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkUpdated | Problem | None:
    """Update Benchmark

     Change a benchmark (`benchmarkId` in the body) and launch what the change makes pending. The change
    applies to the latest version. With an `Idempotency-Key`, a retry with the same key re-applies the
    change and returns the launch the first request made instead of starting another. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (UpdateBenchmarkRequest): Fields left out are unchanged.
            `models`/`evaluators`/`metrics` upsert by key; removal is `remove` only. Routing setup is
            validated here, not in recommendation responses. Set taskLabel, router, and
            routing.primaryMetric together when needed. Unrelated edits to older incomplete benchmarks
            remain allowed. Routing metadata changes do not launch compute. Setup warnings and
            routingResolution explain incomplete input bindings; eligibility does not guarantee
            attributable scores for a particular model version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkUpdated | Problem
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            idempotency_key=idempotency_key,
            tamarind_version=tamarind_version,
        )
    ).parsed
