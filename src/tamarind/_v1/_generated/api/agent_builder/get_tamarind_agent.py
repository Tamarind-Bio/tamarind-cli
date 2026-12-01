from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.tamarind_agent_settings import TamarindAgentSettings
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/agent-builder/tamarind-agent",
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | TamarindAgentSettings:
    if response.status_code == 200:
        response_200 = TamarindAgentSettings.from_dict(response.json())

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
) -> Response[Problem | TamarindAgentSettings]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | TamarindAgentSettings]:
    """Get your Tamarind agent settings

     Your layer of the Tamarind agent's settings, and your organization's beneath it (none outside an
    organization). The response is the agent service's JSON as it stores it, in snake_case: the one
    deliberate exception to the API's camelCase, so it reads the same as the agent builder everywhere
    else.

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | TamarindAgentSettings]
    """

    kwargs = _get_kwargs(
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Problem | TamarindAgentSettings | None:
    """Get your Tamarind agent settings

     Your layer of the Tamarind agent's settings, and your organization's beneath it (none outside an
    organization). The response is the agent service's JSON as it stores it, in snake_case: the one
    deliberate exception to the API's camelCase, so it reads the same as the agent builder everywhere
    else.

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | TamarindAgentSettings
    """

    return sync_detailed(
        client=client,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | TamarindAgentSettings]:
    """Get your Tamarind agent settings

     Your layer of the Tamarind agent's settings, and your organization's beneath it (none outside an
    organization). The response is the agent service's JSON as it stores it, in snake_case: the one
    deliberate exception to the API's camelCase, so it reads the same as the agent builder everywhere
    else.

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | TamarindAgentSettings]
    """

    kwargs = _get_kwargs(
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Problem | TamarindAgentSettings | None:
    """Get your Tamarind agent settings

     Your layer of the Tamarind agent's settings, and your organization's beneath it (none outside an
    organization). The response is the agent service's JSON as it stores it, in snake_case: the one
    deliberate exception to the API's camelCase, so it reads the same as the agent builder everywhere
    else.

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | TamarindAgentSettings
    """

    return (
        await asyncio_detailed(
            client=client,
            tamarind_version=tamarind_version,
        )
    ).parsed
