from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.tamarind_agent_saved import TamarindAgentSaved
from ...models.update_tamarind_agent_body import UpdateTamarindAgentBody
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: UpdateTamarindAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/agent-builder/tamarind-agent",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | TamarindAgentSaved:
    if response.status_code == 200:
        response_200 = TamarindAgentSaved.from_dict(response.json())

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
) -> Response[Problem | TamarindAgentSaved]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateTamarindAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | TamarindAgentSaved]:
    """Save your Tamarind agent settings

     Replaces your own layer of the Tamarind agent's settings. Chats already started keep what they
    started with. Tool names are checked as on an agent's save. The response is the agent service's JSON
    as it stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the
    same as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (UpdateTamarindAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | TamarindAgentSaved]
    """

    kwargs = _get_kwargs(
        body=body,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateTamarindAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | TamarindAgentSaved | None:
    """Save your Tamarind agent settings

     Replaces your own layer of the Tamarind agent's settings. Chats already started keep what they
    started with. Tool names are checked as on an agent's save. The response is the agent service's JSON
    as it stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the
    same as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (UpdateTamarindAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | TamarindAgentSaved
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateTamarindAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | TamarindAgentSaved]:
    """Save your Tamarind agent settings

     Replaces your own layer of the Tamarind agent's settings. Chats already started keep what they
    started with. Tool names are checked as on an agent's save. The response is the agent service's JSON
    as it stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the
    same as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (UpdateTamarindAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | TamarindAgentSaved]
    """

    kwargs = _get_kwargs(
        body=body,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateTamarindAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | TamarindAgentSaved | None:
    """Save your Tamarind agent settings

     Replaces your own layer of the Tamarind agent's settings. Chats already started keep what they
    started with. Tool names are checked as on an agent's save. The response is the agent service's JSON
    as it stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the
    same as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (UpdateTamarindAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | TamarindAgentSaved
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
