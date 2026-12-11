from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.public_problem import PublicProblem
from ...models.public_secret_env_status import PublicSecretEnvStatus
from ...models.public_set_secret_env_value_request import PublicSetSecretEnvValueRequest
from ...types import Response


def _get_kwargs(
    name: str,
    variable: str,
    *,
    body: PublicSetSecretEnvValueRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/custom-tools/{name}/secret-env/{variable}".format(
            name=quote(str(name), safe=""),
            variable=quote(str(variable), safe=""),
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
    variable: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetSecretEnvValueRequest,
) -> Response[PublicProblem | PublicSecretEnvStatus]:
    """Set a secret variable

     Save one secret variable's value, replacing any earlier one, and return the names that have a value.

    Setting the same value again changes nothing.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        variable (str): A variable the tool's config.json lists in `secretEnvVars`.
        body (PublicSetSecretEnvValueRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicProblem | PublicSecretEnvStatus]
    """

    kwargs = _get_kwargs(
        name=name,
        variable=variable,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    name: str,
    variable: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetSecretEnvValueRequest,
) -> PublicProblem | PublicSecretEnvStatus | None:
    """Set a secret variable

     Save one secret variable's value, replacing any earlier one, and return the names that have a value.

    Setting the same value again changes nothing.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        variable (str): A variable the tool's config.json lists in `secretEnvVars`.
        body (PublicSetSecretEnvValueRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicProblem | PublicSecretEnvStatus
    """

    return sync_detailed(
        name=name,
        variable=variable,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    name: str,
    variable: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetSecretEnvValueRequest,
) -> Response[PublicProblem | PublicSecretEnvStatus]:
    """Set a secret variable

     Save one secret variable's value, replacing any earlier one, and return the names that have a value.

    Setting the same value again changes nothing.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        variable (str): A variable the tool's config.json lists in `secretEnvVars`.
        body (PublicSetSecretEnvValueRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicProblem | PublicSecretEnvStatus]
    """

    kwargs = _get_kwargs(
        name=name,
        variable=variable,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    name: str,
    variable: str,
    *,
    client: AuthenticatedClient | Client,
    body: PublicSetSecretEnvValueRequest,
) -> PublicProblem | PublicSecretEnvStatus | None:
    """Set a secret variable

     Save one secret variable's value, replacing any earlier one, and return the names that have a value.

    Setting the same value again changes nothing.

    A change reaches runs at the tool's next build, which copies the saved values into the new version;
    versions
    already built keep theirs. Only someone who can edit the tool may call this.

    Args:
        name (str): The custom tool name.
        variable (str): A variable the tool's config.json lists in `secretEnvVars`.
        body (PublicSetSecretEnvValueRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicProblem | PublicSecretEnvStatus
    """

    return (
        await asyncio_detailed(
            name=name,
            variable=variable,
            client=client,
            body=body,
        )
    ).parsed
