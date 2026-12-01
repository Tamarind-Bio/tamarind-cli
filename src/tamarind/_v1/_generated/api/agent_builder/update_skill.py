from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.skill_saved import SkillSaved
from ...models.update_skill_body import UpdateSkillBody
from ...types import UNSET, Response, Unset


def _get_kwargs(
    skill_id: str,
    *,
    body: UpdateSkillBody,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/agent-builder/skills/{skill_id}".format(
            skill_id=quote(str(skill_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | SkillSaved:
    if response.status_code == 200:
        response_200 = SkillSaved.from_dict(response.json())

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
) -> Response[Problem | SkillSaved]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    skill_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateSkillBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SkillSaved]:
    """Save a new version of a skill

     Saves a new version of a skill: its whole SKILL.md, and its files, sent or kept from a saved version
    by path (`keepFiles`). A version that moved on since you read it is 409 `agent_builder_conflict`.
    The response is the agent service's JSON as it stores it, in snake_case: the one deliberate
    exception to the API's camelCase, so it reads the same as the agent builder everywhere else.

    Args:
        skill_id (str):
        tamarind_version (str | Unset):
        body (UpdateSkillBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SkillSaved]
    """

    kwargs = _get_kwargs(
        skill_id=skill_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    skill_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateSkillBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SkillSaved | None:
    """Save a new version of a skill

     Saves a new version of a skill: its whole SKILL.md, and its files, sent or kept from a saved version
    by path (`keepFiles`). A version that moved on since you read it is 409 `agent_builder_conflict`.
    The response is the agent service's JSON as it stores it, in snake_case: the one deliberate
    exception to the API's camelCase, so it reads the same as the agent builder everywhere else.

    Args:
        skill_id (str):
        tamarind_version (str | Unset):
        body (UpdateSkillBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SkillSaved
    """

    return sync_detailed(
        skill_id=skill_id,
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    skill_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateSkillBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SkillSaved]:
    """Save a new version of a skill

     Saves a new version of a skill: its whole SKILL.md, and its files, sent or kept from a saved version
    by path (`keepFiles`). A version that moved on since you read it is 409 `agent_builder_conflict`.
    The response is the agent service's JSON as it stores it, in snake_case: the one deliberate
    exception to the API's camelCase, so it reads the same as the agent builder everywhere else.

    Args:
        skill_id (str):
        tamarind_version (str | Unset):
        body (UpdateSkillBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SkillSaved]
    """

    kwargs = _get_kwargs(
        skill_id=skill_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    skill_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateSkillBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SkillSaved | None:
    """Save a new version of a skill

     Saves a new version of a skill: its whole SKILL.md, and its files, sent or kept from a saved version
    by path (`keepFiles`). A version that moved on since you read it is 409 `agent_builder_conflict`.
    The response is the agent service's JSON as it stores it, in snake_case: the one deliberate
    exception to the API's camelCase, so it reads the same as the agent builder everywhere else.

    Args:
        skill_id (str):
        tamarind_version (str | Unset):
        body (UpdateSkillBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SkillSaved
    """

    return (
        await asyncio_detailed(
            skill_id=skill_id,
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
