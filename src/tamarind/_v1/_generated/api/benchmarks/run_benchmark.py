from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_run_launch import BenchmarkRunLaunch
from ...models.problem import Problem
from ...models.run_benchmark_request import RunBenchmarkRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    benchmark_id: str,
    *,
    body: RunBenchmarkRequest | Unset = UNSET,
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
        "url": "/benchmarks/{benchmark_id}/run".format(
            benchmark_id=quote(str(benchmark_id), safe=""),
        ),
    }

    if not isinstance(body, Unset):
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BenchmarkRunLaunch | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkRunLaunch.from_dict(response.json())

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
) -> Response[BenchmarkRunLaunch | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RunBenchmarkRequest | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkRunLaunch | Problem]:
    """Run Benchmark

     Launch the benchmark's pending cells (`retry`: also failed and stopped ones; `rerun`: every cell).
    With an `Idempotency-Key`, a retry with the same key returns the launch the first request made
    instead of starting another. Without one, a launch already in progress is reported, not doubled.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (RunBenchmarkRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkRunLaunch | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RunBenchmarkRequest | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkRunLaunch | Problem | None:
    """Run Benchmark

     Launch the benchmark's pending cells (`retry`: also failed and stopped ones; `rerun`: every cell).
    With an `Idempotency-Key`, a retry with the same key returns the launch the first request made
    instead of starting another. Without one, a launch already in progress is reported, not doubled.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (RunBenchmarkRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkRunLaunch | Problem
    """

    return sync_detailed(
        benchmark_id=benchmark_id,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RunBenchmarkRequest | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkRunLaunch | Problem]:
    """Run Benchmark

     Launch the benchmark's pending cells (`retry`: also failed and stopped ones; `rerun`: every cell).
    With an `Idempotency-Key`, a retry with the same key returns the launch the first request made
    instead of starting another. Without one, a launch already in progress is reported, not doubled.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (RunBenchmarkRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkRunLaunch | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
        body=body,
        idempotency_key=idempotency_key,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RunBenchmarkRequest | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkRunLaunch | Problem | None:
    """Run Benchmark

     Launch the benchmark's pending cells (`retry`: also failed and stopped ones; `rerun`: every cell).
    With an `Idempotency-Key`, a retry with the same key returns the launch the first request made
    instead of starting another. Without one, a launch already in progress is reported, not doubled.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        idempotency_key (str | Unset):
        tamarind_version (str | Unset):
        body (RunBenchmarkRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkRunLaunch | Problem
    """

    return (
        await asyncio_detailed(
            benchmark_id=benchmark_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
            tamarind_version=tamarind_version,
        )
    ).parsed
