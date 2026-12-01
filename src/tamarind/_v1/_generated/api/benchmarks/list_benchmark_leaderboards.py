from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_leaderboard_list import BenchmarkLeaderboardList
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    scope: str | Unset = "mine",
    task: None | str | Unset = UNSET,
    tool: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    params["scope"] = scope

    json_task: None | str | Unset
    if isinstance(task, Unset):
        json_task = UNSET
    else:
        json_task = task
    params["task"] = json_task

    json_tool: None | str | Unset
    if isinstance(tool, Unset):
        json_tool = UNSET
    else:
        json_tool = tool
    params["tool"] = json_tool

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/benchmarks/leaderboards",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BenchmarkLeaderboardList | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkLeaderboardList.from_dict(response.json())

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
) -> Response[BenchmarkLeaderboardList | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    scope: str | Unset = "mine",
    task: None | str | Unset = UNSET,
    tool: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkLeaderboardList | Problem]:
    """List Benchmark Leaderboards

     Every benchmark's leaderboard as of its latest saved results, newest first, in one call: each
    model's value, `n` and rank per metric, each metric's best models (`best`, several on a tie) and the
    board's primary metric. Not paged: there is no cursor, and `limit` (1-500, default 100) caps the
    list. `scope` as for `listBenchmarks`: `mine` (default), `org` (the organization's, when it shares
    teammates' work) or `public` (Tamarind's published benchmarks, readable by every account); `task`
    and `tool` (benchmarks with a model of that tool) narrow it. A benchmark appears once its results
    have been saved since leaderboards were kept. One whose group you can't read now, or whose saved
    results were built under another score-sharing setting, is left out and counted in `withheld`.
    Starts no jobs, but a read may request a snapshot refresh: a benchmark left out for its score-
    sharing setting is queued to have its results saved again, in the background, so it comes back.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        scope (str | Unset):  Default: 'mine'.
        task (None | str | Unset):
        tool (None | str | Unset):
        limit (int | Unset):  Default: 100.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkLeaderboardList | Problem]
    """

    kwargs = _get_kwargs(
        scope=scope,
        task=task,
        tool=tool,
        limit=limit,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    scope: str | Unset = "mine",
    task: None | str | Unset = UNSET,
    tool: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkLeaderboardList | Problem | None:
    """List Benchmark Leaderboards

     Every benchmark's leaderboard as of its latest saved results, newest first, in one call: each
    model's value, `n` and rank per metric, each metric's best models (`best`, several on a tie) and the
    board's primary metric. Not paged: there is no cursor, and `limit` (1-500, default 100) caps the
    list. `scope` as for `listBenchmarks`: `mine` (default), `org` (the organization's, when it shares
    teammates' work) or `public` (Tamarind's published benchmarks, readable by every account); `task`
    and `tool` (benchmarks with a model of that tool) narrow it. A benchmark appears once its results
    have been saved since leaderboards were kept. One whose group you can't read now, or whose saved
    results were built under another score-sharing setting, is left out and counted in `withheld`.
    Starts no jobs, but a read may request a snapshot refresh: a benchmark left out for its score-
    sharing setting is queued to have its results saved again, in the background, so it comes back.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        scope (str | Unset):  Default: 'mine'.
        task (None | str | Unset):
        tool (None | str | Unset):
        limit (int | Unset):  Default: 100.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkLeaderboardList | Problem
    """

    return sync_detailed(
        client=client,
        scope=scope,
        task=task,
        tool=tool,
        limit=limit,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    scope: str | Unset = "mine",
    task: None | str | Unset = UNSET,
    tool: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkLeaderboardList | Problem]:
    """List Benchmark Leaderboards

     Every benchmark's leaderboard as of its latest saved results, newest first, in one call: each
    model's value, `n` and rank per metric, each metric's best models (`best`, several on a tie) and the
    board's primary metric. Not paged: there is no cursor, and `limit` (1-500, default 100) caps the
    list. `scope` as for `listBenchmarks`: `mine` (default), `org` (the organization's, when it shares
    teammates' work) or `public` (Tamarind's published benchmarks, readable by every account); `task`
    and `tool` (benchmarks with a model of that tool) narrow it. A benchmark appears once its results
    have been saved since leaderboards were kept. One whose group you can't read now, or whose saved
    results were built under another score-sharing setting, is left out and counted in `withheld`.
    Starts no jobs, but a read may request a snapshot refresh: a benchmark left out for its score-
    sharing setting is queued to have its results saved again, in the background, so it comes back.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        scope (str | Unset):  Default: 'mine'.
        task (None | str | Unset):
        tool (None | str | Unset):
        limit (int | Unset):  Default: 100.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkLeaderboardList | Problem]
    """

    kwargs = _get_kwargs(
        scope=scope,
        task=task,
        tool=tool,
        limit=limit,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    scope: str | Unset = "mine",
    task: None | str | Unset = UNSET,
    tool: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkLeaderboardList | Problem | None:
    """List Benchmark Leaderboards

     Every benchmark's leaderboard as of its latest saved results, newest first, in one call: each
    model's value, `n` and rank per metric, each metric's best models (`best`, several on a tie) and the
    board's primary metric. Not paged: there is no cursor, and `limit` (1-500, default 100) caps the
    list. `scope` as for `listBenchmarks`: `mine` (default), `org` (the organization's, when it shares
    teammates' work) or `public` (Tamarind's published benchmarks, readable by every account); `task`
    and `tool` (benchmarks with a model of that tool) narrow it. A benchmark appears once its results
    have been saved since leaderboards were kept. One whose group you can't read now, or whose saved
    results were built under another score-sharing setting, is left out and counted in `withheld`.
    Starts no jobs, but a read may request a snapshot refresh: a benchmark left out for its score-
    sharing setting is queued to have its results saved again, in the background, so it comes back.
    Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        scope (str | Unset):  Default: 'mine'.
        task (None | str | Unset):
        tool (None | str | Unset):
        limit (int | Unset):  Default: 100.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkLeaderboardList | Problem
    """

    return (
        await asyncio_detailed(
            client=client,
            scope=scope,
            task=task,
            tool=tool,
            limit=limit,
            tamarind_version=tamarind_version,
        )
    ).parsed
