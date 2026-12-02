from http import HTTPStatus
from typing import Any, cast

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    expected_rev: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    params["expectedRev"] = expected_rev

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/organization/webhook",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | Problem:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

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
) -> Response[Any | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    expected_rev: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Any | Problem]:
    """Delete your organization's webhook

     Removes the webhook; no more events are delivered. 204 also when none is configured. Send the `rev`
    you read
    as `expectedRev` to refuse the delete (409 `webhook_changed`) if it changed since. Only your
    organization's
    service accounts can call it, with their key or an OAuth token. A person's API key counts as a
    member here,
    so it's 403 `service_account_required`; an admin can manage the webhook in the app, under
    Organization,
    Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        expected_rev (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Problem]
    """

    kwargs = _get_kwargs(
        expected_rev=expected_rev,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    expected_rev: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Any | Problem | None:
    """Delete your organization's webhook

     Removes the webhook; no more events are delivered. 204 also when none is configured. Send the `rev`
    you read
    as `expectedRev` to refuse the delete (409 `webhook_changed`) if it changed since. Only your
    organization's
    service accounts can call it, with their key or an OAuth token. A person's API key counts as a
    member here,
    so it's 403 `service_account_required`; an admin can manage the webhook in the app, under
    Organization,
    Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        expected_rev (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Problem
    """

    return sync_detailed(
        client=client,
        expected_rev=expected_rev,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    expected_rev: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Any | Problem]:
    """Delete your organization's webhook

     Removes the webhook; no more events are delivered. 204 also when none is configured. Send the `rev`
    you read
    as `expectedRev` to refuse the delete (409 `webhook_changed`) if it changed since. Only your
    organization's
    service accounts can call it, with their key or an OAuth token. A person's API key counts as a
    member here,
    so it's 403 `service_account_required`; an admin can manage the webhook in the app, under
    Organization,
    Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        expected_rev (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Problem]
    """

    kwargs = _get_kwargs(
        expected_rev=expected_rev,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    expected_rev: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Any | Problem | None:
    """Delete your organization's webhook

     Removes the webhook; no more events are delivered. 204 also when none is configured. Send the `rev`
    you read
    as `expectedRev` to refuse the delete (409 `webhook_changed`) if it changed since. Only your
    organization's
    service accounts can call it, with their key or an OAuth token. A person's API key counts as a
    member here,
    so it's 403 `service_account_required`; an admin can manage the webhook in the app, under
    Organization,
    Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        expected_rev (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Problem
    """

    return (
        await asyncio_detailed(
            client=client,
            expected_rev=expected_rev,
            tamarind_version=tamarind_version,
        )
    ).parsed
