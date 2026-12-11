from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.public_problem import PublicProblem
from ...models.public_secret_env_status import PublicSecretEnvStatus
from ...models.public_set_secret_env_values_request import PublicSetSecretEnvValuesRequest
from ...types import Response


def _get_kwargs(
    name: str,
    *,
    body: PublicSetSecretEnvValuesRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/custom-tools/{name}/secret-env".format(
            name=quote(str(name), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PublicProblem | PublicSecretEnvStatus:
    if response.status_code == 200:
        response_200 = PublicSecretEnvStatus.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PublicProblem.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PublicProblem.from_dict(response.json())

        return response_401

    if response.status_code == 404:
        response_404 = PublicProblem.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = PublicProblem.from_dict(response.json())

        return response_422

    if response.status_code == 503:
        response_503 = PublicProblem.from_dict(response.json())

        return response_503

    response_default = PublicProblem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PublicProblem | PublicSecretEnvStatus]:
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
    body: PublicSetSecretEnvValuesRequest,
) -> Response[PublicProblem | PublicSecretEnvStatus]:
    """Set several secret variables

     Set or clear several secret variables in one write, and return the names that have a value.

    Use this rather than parallel single-variable calls: those each rewrite the tool's saved values and
    can lose
    one another's change.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        body (PublicSetSecretEnvValuesRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicProblem | PublicSecretEnvStatus]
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
    body: PublicSetSecretEnvValuesRequest,
) -> PublicProblem | PublicSecretEnvStatus | None:
    """Set several secret variables

     Set or clear several secret variables in one write, and return the names that have a value.

    Use this rather than parallel single-variable calls: those each rewrite the tool's saved values and
    can lose
    one another's change.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        body (PublicSetSecretEnvValuesRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicProblem | PublicSecretEnvStatus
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
    body: PublicSetSecretEnvValuesRequest,
) -> Response[PublicProblem | PublicSecretEnvStatus]:
    """Set several secret variables

     Set or clear several secret variables in one write, and return the names that have a value.

    Use this rather than parallel single-variable calls: those each rewrite the tool's saved values and
    can lose
    one another's change.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        body (PublicSetSecretEnvValuesRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicProblem | PublicSecretEnvStatus]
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
    body: PublicSetSecretEnvValuesRequest,
) -> PublicProblem | PublicSecretEnvStatus | None:
    """Set several secret variables

     Set or clear several secret variables in one write, and return the names that have a value.

    Use this rather than parallel single-variable calls: those each rewrite the tool's saved values and
    can lose
    one another's change.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        body (PublicSetSecretEnvValuesRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicProblem | PublicSecretEnvStatus
    """

    return (
        await asyncio_detailed(
            name=name,
            client=client,
            body=body,
        )
    ).parsed
