from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_detail import BenchmarkDetail
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    benchmark_id: str,
    *,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/benchmarks/{benchmark_id}".format(
            benchmark_id=quote(str(benchmark_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BenchmarkDetail | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkDetail.from_dict(response.json())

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
) -> Response[BenchmarkDetail | Problem]:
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
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkDetail | Problem]:
    """Get Benchmark

     A benchmark you own or can read in your organization: its definition, status and spend, with
    `canEdit` and `canPublish`. A hosted board answers by its `public:*` id (`source: hosted`), with its
    own descriptor. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization
    is 403 `organization_required`.

    Args:
        benchmark_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkDetail | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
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
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkDetail | Problem | None:
    """Get Benchmark

     A benchmark you own or can read in your organization: its definition, status and spend, with
    `canEdit` and `canPublish`. A hosted board answers by its `public:*` id (`source: hosted`), with its
    own descriptor. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization
    is 403 `organization_required`.

    Args:
        benchmark_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkDetail | Problem
    """

    return sync_detailed(
        benchmark_id=benchmark_id,
        client=client,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkDetail | Problem]:
    """Get Benchmark

     A benchmark you own or can read in your organization: its definition, status and spend, with
    `canEdit` and `canPublish`. A hosted board answers by its `public:*` id (`source: hosted`), with its
    own descriptor. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization
    is 403 `organization_required`.

    Args:
        benchmark_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkDetail | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkDetail | Problem | None:
    """Get Benchmark

     A benchmark you own or can read in your organization: its definition, status and spend, with
    `canEdit` and `canPublish`. A hosted board answers by its `public:*` id (`source: hosted`), with its
    own descriptor. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization
    is 403 `organization_required`.

    Args:
        benchmark_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkDetail | Problem
    """

    return (
        await asyncio_detailed(
            benchmark_id=benchmark_id,
            client=client,
            tamarind_version=tamarind_version,
        )
    ).parsed
