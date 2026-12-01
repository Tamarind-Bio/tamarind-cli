from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.agent_validation import AgentValidation
from ...models.problem import Problem
from ...models.validate_agent_body import ValidateAgentBody
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: ValidateAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/agent-builder/agents/validate",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> AgentValidation | Problem:
    if response.status_code == 200:
        response_200 = AgentValidation.from_dict(response.json())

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
) -> Response[AgentValidation | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: ValidateAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[AgentValidation | Problem]:
    """Check a save of an agent

     Checks what `createAgent`, `updateAgent` or `updateTamarindAgent` would be refused for, with nothing
    saved: `{ok, problems}`, every problem at once, as sentences. Name the agent by `agentId`
    (`tamarind` for the Tamarind agent), or leave it out to check a new one. For a saved agent, or the
    Tamarind agent, the answer also says what the save would change (`changes`) and store
    (`definition`). A tool name that is not a tool you can run is one of the `problems`, not a refusal.
    A check writes nothing, so a 503 is safe to retry. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (ValidateAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AgentValidation | Problem]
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
    body: ValidateAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> AgentValidation | Problem | None:
    """Check a save of an agent

     Checks what `createAgent`, `updateAgent` or `updateTamarindAgent` would be refused for, with nothing
    saved: `{ok, problems}`, every problem at once, as sentences. Name the agent by `agentId`
    (`tamarind` for the Tamarind agent), or leave it out to check a new one. For a saved agent, or the
    Tamarind agent, the answer also says what the save would change (`changes`) and store
    (`definition`). A tool name that is not a tool you can run is one of the `problems`, not a refusal.
    A check writes nothing, so a 503 is safe to retry. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (ValidateAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AgentValidation | Problem
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: ValidateAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[AgentValidation | Problem]:
    """Check a save of an agent

     Checks what `createAgent`, `updateAgent` or `updateTamarindAgent` would be refused for, with nothing
    saved: `{ok, problems}`, every problem at once, as sentences. Name the agent by `agentId`
    (`tamarind` for the Tamarind agent), or leave it out to check a new one. For a saved agent, or the
    Tamarind agent, the answer also says what the save would change (`changes`) and store
    (`definition`). A tool name that is not a tool you can run is one of the `problems`, not a refusal.
    A check writes nothing, so a 503 is safe to retry. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (ValidateAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AgentValidation | Problem]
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
    body: ValidateAgentBody,
    tamarind_version: str | Unset = UNSET,
) -> AgentValidation | Problem | None:
    """Check a save of an agent

     Checks what `createAgent`, `updateAgent` or `updateTamarindAgent` would be refused for, with nothing
    saved: `{ok, problems}`, every problem at once, as sentences. Name the agent by `agentId`
    (`tamarind` for the Tamarind agent), or leave it out to check a new one. For a saved agent, or the
    Tamarind agent, the answer also says what the save would change (`changes`) and store
    (`definition`). A tool name that is not a tool you can run is one of the `problems`, not a refusal.
    A check writes nothing, so a 503 is safe to retry. The response is the agent service's JSON as it
    stores it, in snake_case: the one deliberate exception to the API's camelCase, so it reads the same
    as the agent builder everywhere else.

    Args:
        tamarind_version (str | Unset):
        body (ValidateAgentBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AgentValidation | Problem
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
