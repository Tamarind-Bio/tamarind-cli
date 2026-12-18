from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.public_custom_tool_project import PublicCustomToolProject
from ...models.public_problem import PublicProblem
from ...models.public_set_custom_tool_project_request import PublicSetCustomToolProjectRequest
from ...types import Response


def _get_kwargs(
    name: str,
    *,
    body: PublicSetCustomToolProjectRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/custom-tools/{name}/project".format(
            name=quote(str(name), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PublicCustomToolProject | PublicProblem:
    if response.status_code == 200:
        response_200 = PublicCustomToolProject.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = PublicProblem.from_dict(response.json())

        return response_401

    if response.status_code == 404:
        response_404 = PublicProblem.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = PublicProblem.from_dict(response.json())

        return response_422

    response_default = PublicProblem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PublicCustomToolProject | PublicProblem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    name: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetCustomToolProjectRequest,
) -> Response[PublicCustomToolProject | PublicProblem]:
    """Set a custom tool's project

     File a custom tool in a project, move it to another, or take it out (`projectId: null`).

    Only the tool's owner or an organization admin can. An organization that requires every custom tool
    to be in a project
    refuses to take the tool out of its project, and to move it into a personal project.

    Args:
        name (str): The custom tool name.
        body (PublicSetCustomToolProjectRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicCustomToolProject | PublicProblem]
    """

    kwargs = _get_kwargs(
        name=name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    name: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetCustomToolProjectRequest,
) -> PublicCustomToolProject | PublicProblem | None:
    """Set a custom tool's project

     File a custom tool in a project, move it to another, or take it out (`projectId: null`).

    Only the tool's owner or an organization admin can. An organization that requires every custom tool
    to be in a project
    refuses to take the tool out of its project, and to move it into a personal project.

    Args:
        name (str): The custom tool name.
        body (PublicSetCustomToolProjectRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicCustomToolProject | PublicProblem
    """

    return sync_detailed(
        name=name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    name: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetCustomToolProjectRequest,
) -> Response[PublicCustomToolProject | PublicProblem]:
    """Set a custom tool's project

     File a custom tool in a project, move it to another, or take it out (`projectId: null`).

    Only the tool's owner or an organization admin can. An organization that requires every custom tool
    to be in a project
    refuses to take the tool out of its project, and to move it into a personal project.

    Args:
        name (str): The custom tool name.
        body (PublicSetCustomToolProjectRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicCustomToolProject | PublicProblem]
    """

    kwargs = _get_kwargs(
        name=name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    name: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetCustomToolProjectRequest,
) -> PublicCustomToolProject | PublicProblem | None:
    """Set a custom tool's project

     File a custom tool in a project, move it to another, or take it out (`projectId: null`).

    Only the tool's owner or an organization admin can. An organization that requires every custom tool
    to be in a project
    refuses to take the tool out of its project, and to move it into a personal project.

    Args:
        name (str): The custom tool name.
        body (PublicSetCustomToolProjectRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicCustomToolProject | PublicProblem
    """

    return (
        await asyncio_detailed(
            name=name,
            client=client,
            body=body,
        )
    ).parsed
