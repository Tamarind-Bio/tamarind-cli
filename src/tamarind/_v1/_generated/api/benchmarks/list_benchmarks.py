from http import HTTPStatus
from typing import Any
from uuid import UUID

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_page import BenchmarkPage
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = UNSET,
    scope: str | Unset = UNSET,
    group_id: None | Unset | UUID = UNSET,
    created_by: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    json_cursor: None | str | Unset
    if isinstance(cursor, Unset):
        json_cursor = UNSET
    else:
        json_cursor = cursor
    params["cursor"] = json_cursor

    params["limit"] = limit

    params["scope"] = scope

    json_group_id: None | str | Unset
    if isinstance(group_id, Unset):
        json_group_id = UNSET
    elif isinstance(group_id, UUID):
        json_group_id = str(group_id)
    else:
        json_group_id = group_id
    params["groupId"] = json_group_id

    json_created_by: None | str | Unset
    if isinstance(created_by, Unset):
        json_created_by = UNSET
    else:
        json_created_by = created_by
    params["createdBy"] = json_created_by

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/benchmarks",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BenchmarkPage | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkPage.from_dict(response.json())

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
) -> Response[BenchmarkPage | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = UNSET,
    scope: str | Unset = UNSET,
    group_id: None | Unset | UUID = UNSET,
    created_by: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkPage | Problem]:
    """List Benchmarks

     `scope=mine` (default): your benchmarks. `scope=org`: every benchmark in your organization, read-
    only, when the organization shares teammates' work (otherwise your own, as pipelines and molecules
    list). `groupId`: only the benchmarks whose dataset is that Molecules group (same scoping).
    `createdBy`: only that member's benchmarks (an email, compared case-insensitively), within the same
    scoping: it never shows a benchmark the scope hides. `nextCursor` is opaque: send it back as
    `cursor` unchanged. A cursor that was changed, made up or taken from another list is 400
    `invalid_cursor`. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no
    organization is 403 `organization_required`.

    Args:
        cursor (None | str | Unset):
        limit (int | Unset): Default: 25.
        scope (str | Unset): Default: 'mine'.
        group_id (None | Unset | UUID):
        created_by (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkPage | Problem]
    """

    kwargs = _get_kwargs(
        cursor=cursor,
        limit=limit,
        scope=scope,
        group_id=group_id,
        created_by=created_by,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = UNSET,
    scope: str | Unset = UNSET,
    group_id: None | Unset | UUID = UNSET,
    created_by: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkPage | Problem | None:
    """List Benchmarks

     `scope=mine` (default): your benchmarks. `scope=org`: every benchmark in your organization, read-
    only, when the organization shares teammates' work (otherwise your own, as pipelines and molecules
    list). `groupId`: only the benchmarks whose dataset is that Molecules group (same scoping).
    `createdBy`: only that member's benchmarks (an email, compared case-insensitively), within the same
    scoping: it never shows a benchmark the scope hides. `nextCursor` is opaque: send it back as
    `cursor` unchanged. A cursor that was changed, made up or taken from another list is 400
    `invalid_cursor`. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no
    organization is 403 `organization_required`.

    Args:
        cursor (None | str | Unset):
        limit (int | Unset): Default: 25.
        scope (str | Unset): Default: 'mine'.
        group_id (None | Unset | UUID):
        created_by (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkPage | Problem
    """

    return sync_detailed(
        client=client,
        cursor=cursor,
        limit=limit,
        scope=scope,
        group_id=group_id,
        created_by=created_by,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = UNSET,
    scope: str | Unset = UNSET,
    group_id: None | Unset | UUID = UNSET,
    created_by: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[BenchmarkPage | Problem]:
    """List Benchmarks

     `scope=mine` (default): your benchmarks. `scope=org`: every benchmark in your organization, read-
    only, when the organization shares teammates' work (otherwise your own, as pipelines and molecules
    list). `groupId`: only the benchmarks whose dataset is that Molecules group (same scoping).
    `createdBy`: only that member's benchmarks (an email, compared case-insensitively), within the same
    scoping: it never shows a benchmark the scope hides. `nextCursor` is opaque: send it back as
    `cursor` unchanged. A cursor that was changed, made up or taken from another list is 400
    `invalid_cursor`. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no
    organization is 403 `organization_required`.

    Args:
        cursor (None | str | Unset):
        limit (int | Unset): Default: 25.
        scope (str | Unset): Default: 'mine'.
        group_id (None | Unset | UUID):
        created_by (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BenchmarkPage | Problem]
    """

    kwargs = _get_kwargs(
        cursor=cursor,
        limit=limit,
        scope=scope,
        group_id=group_id,
        created_by=created_by,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = UNSET,
    scope: str | Unset = UNSET,
    group_id: None | Unset | UUID = UNSET,
    created_by: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> BenchmarkPage | Problem | None:
    """List Benchmarks

     `scope=mine` (default): your benchmarks. `scope=org`: every benchmark in your organization, read-
    only, when the organization shares teammates' work (otherwise your own, as pipelines and molecules
    list). `groupId`: only the benchmarks whose dataset is that Molecules group (same scoping).
    `createdBy`: only that member's benchmarks (an email, compared case-insensitively), within the same
    scoping: it never shows a benchmark the scope hides. `nextCursor` is opaque: send it back as
    `cursor` unchanged. A cursor that was changed, made up or taken from another list is 400
    `invalid_cursor`. Behind the `benchmarks-new` flag (off: 404 `not_found`); a caller in no
    organization is 403 `organization_required`.

    Args:
        cursor (None | str | Unset):
        limit (int | Unset): Default: 25.
        scope (str | Unset): Default: 'mine'.
        group_id (None | Unset | UUID):
        created_by (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BenchmarkPage | Problem
    """

    return (
        await asyncio_detailed(
            client=client,
            cursor=cursor,
            limit=limit,
            scope=scope,
            group_id=group_id,
            created_by=created_by,
            tamarind_version=tamarind_version,
        )
    ).parsed
