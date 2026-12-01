from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.builder_version_list import BuilderVersionList
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    agent_id: str,
    *,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/agent-builder/agents/{agent_id}/versions".format(
            agent_id=quote(str(agent_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BuilderVersionList | Problem:
    if response.status_code == 200:
        response_200 = BuilderVersionList.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Problem.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Problem.from_dict(response.json())

        return response_401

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
) -> Response[BuilderVersionList | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[BuilderVersionList | Problem]:
    """List an agent's versions

     The versions of an agent you can read, newest first, each `{version, created_at, created_by}`: every
    saved one for its creator, and every one ever published for a colleague. The whole list comes in one
    answer. Read one with `getAgent` and `version`. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        agent_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BuilderVersionList | Problem]
    """

    kwargs = _get_kwargs(
        agent_id=agent_id,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> BuilderVersionList | Problem | None:
    """List an agent's versions

     The versions of an agent you can read, newest first, each `{version, created_at, created_by}`: every
    saved one for its creator, and every one ever published for a colleague. The whole list comes in one
    answer. Read one with `getAgent` and `version`. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        agent_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BuilderVersionList | Problem
    """

    return sync_detailed(
        agent_id=agent_id,
        client=client,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[BuilderVersionList | Problem]:
    """List an agent's versions

     The versions of an agent you can read, newest first, each `{version, created_at, created_by}`: every
    saved one for its creator, and every one ever published for a colleague. The whole list comes in one
    answer. Read one with `getAgent` and `version`. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        agent_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BuilderVersionList | Problem]
    """

    kwargs = _get_kwargs(
        agent_id=agent_id,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> BuilderVersionList | Problem | None:
    """List an agent's versions

     The versions of an agent you can read, newest first, each `{version, created_at, created_by}`: every
    saved one for its creator, and every one ever published for a colleague. The whole list comes in one
    answer. Read one with `getAgent` and `version`. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        agent_id (str):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BuilderVersionList | Problem
    """

    return (
        await asyncio_detailed(
            agent_id=agent_id,
            client=client,
            tamarind_version=tamarind_version,
        )
    ).parsed
