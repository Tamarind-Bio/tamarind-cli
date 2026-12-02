from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.agent_detail import AgentDetail
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    agent_id: str,
    *,
    version: int | None | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    json_version: int | None | Unset
    if isinstance(version, Unset):
        json_version = UNSET
    else:
        json_version = version
    params["version"] = json_version

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/agent-builder/agents/{agent_id}".format(
            agent_id=quote(str(agent_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AgentDetail | Problem:
    if response.status_code == 200:
        response_200 = AgentDetail.from_dict(response.json())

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
) -> Response[AgentDetail | Problem]:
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
    version: int | None | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[AgentDetail | Problem]:
    """Get an agent

     An agent and the version you read of it: its latest for its creator, the published one for a
    colleague, or the one `version` names. The response is the agent service's JSON as it stores it, in
    snake_case: the one deliberate exception to the API's camelCase, so it reads the same as the agent
    builder everywhere else.

    Args:
        agent_id (str):
        version (int | None | Unset): An older version to read. The latest when left out.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AgentDetail | Problem]
    """

    kwargs = _get_kwargs(
        agent_id=agent_id,
        version=version,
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
    version: int | None | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> AgentDetail | Problem | None:
    """Get an agent

     An agent and the version you read of it: its latest for its creator, the published one for a
    colleague, or the one `version` names. The response is the agent service's JSON as it stores it, in
    snake_case: the one deliberate exception to the API's camelCase, so it reads the same as the agent
    builder everywhere else.

    Args:
        agent_id (str):
        version (int | None | Unset): An older version to read. The latest when left out.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AgentDetail | Problem
    """

    return sync_detailed(
        agent_id=agent_id,
        client=client,
        version=version,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | None | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[AgentDetail | Problem]:
    """Get an agent

     An agent and the version you read of it: its latest for its creator, the published one for a
    colleague, or the one `version` names. The response is the agent service's JSON as it stores it, in
    snake_case: the one deliberate exception to the API's camelCase, so it reads the same as the agent
    builder everywhere else.

    Args:
        agent_id (str):
        version (int | None | Unset): An older version to read. The latest when left out.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AgentDetail | Problem]
    """

    kwargs = _get_kwargs(
        agent_id=agent_id,
        version=version,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    agent_id: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | None | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> AgentDetail | Problem | None:
    """Get an agent

     An agent and the version you read of it: its latest for its creator, the published one for a
    colleague, or the one `version` names. The response is the agent service's JSON as it stores it, in
    snake_case: the one deliberate exception to the API's camelCase, so it reads the same as the agent
    builder everywhere else.

    Args:
        agent_id (str):
        version (int | None | Unset): An older version to read. The latest when left out.
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AgentDetail | Problem
    """

    return (
        await asyncio_detailed(
            agent_id=agent_id,
            client=client,
            version=version,
            tamarind_version=tamarind_version,
        )
    ).parsed
