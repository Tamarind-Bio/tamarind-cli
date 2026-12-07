from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.public_config_validation import PublicConfigValidation
from ...models.public_problem import PublicProblem
from ...models.public_validate_config_request import PublicValidateConfigRequest
from ...types import Response


def _get_kwargs(
    *,
    body: PublicValidateConfigRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/custom-tools/validate-config",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> PublicConfigValidation | PublicProblem:
    if response.status_code == 200:
        response_200 = PublicConfigValidation.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = PublicProblem.from_dict(response.json())

        return response_401

    if response.status_code == 422:
        response_422 = PublicProblem.from_dict(response.json())

        return response_422

    response_default = PublicProblem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[PublicConfigValidation | PublicProblem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PublicValidateConfigRequest,
) -> Response[PublicConfigValidation | PublicProblem]:
    """Validate a tool config

     Check a `config.json` against the contract a build applies, before spending a build on it.

    Creates and changes nothing, and the tool need not exist. A config that fails is a successful
    check: the response is 200 with `valid: false` and the reason a build would give. It does not
    look at the rest of the source, so a build can still be refused for a missing `Dockerfile` or
    `run.sh`.

    Args:
        body (PublicValidateConfigRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicConfigValidation | PublicProblem]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: PublicValidateConfigRequest,
) -> PublicConfigValidation | PublicProblem | None:
    """Validate a tool config

     Check a `config.json` against the contract a build applies, before spending a build on it.

    Creates and changes nothing, and the tool need not exist. A config that fails is a successful
    check: the response is 200 with `valid: false` and the reason a build would give. It does not
    look at the rest of the source, so a build can still be refused for a missing `Dockerfile` or
    `run.sh`.

    Args:
        body (PublicValidateConfigRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicConfigValidation | PublicProblem
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: PublicValidateConfigRequest,
) -> Response[PublicConfigValidation | PublicProblem]:
    """Validate a tool config

     Check a `config.json` against the contract a build applies, before spending a build on it.

    Creates and changes nothing, and the tool need not exist. A config that fails is a successful
    check: the response is 200 with `valid: false` and the reason a build would give. It does not
    look at the rest of the source, so a build can still be refused for a missing `Dockerfile` or
    `run.sh`.

    Args:
        body (PublicValidateConfigRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PublicConfigValidation | PublicProblem]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: PublicValidateConfigRequest,
) -> PublicConfigValidation | PublicProblem | None:
    """Validate a tool config

     Check a `config.json` against the contract a build applies, before spending a build on it.

    Creates and changes nothing, and the tool need not exist. A config that fails is a successful
    check: the response is 200 with `valid: false` and the reason a build would give. It does not
    look at the rest of the source, so a build can still be refused for a missing `Dockerfile` or
    `run.sh`.

    Args:
        body (PublicValidateConfigRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PublicConfigValidation | PublicProblem
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
