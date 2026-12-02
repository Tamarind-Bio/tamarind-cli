from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.webhook import Webhook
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
        "url": "/organization/webhook",
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | Webhook:
    if response.status_code == 200:
        response_200 = Webhook.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = Problem.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = Problem.from_dict(response.json())

        return response_403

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
) -> Response[Problem | Webhook]:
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
) -> Response[Problem | Webhook]:
    """Get your organization's webhook

     Your organization's webhook: where events go, which ones, and whether it's verified. Deliveries go
    out only
    while it's both `enabled` and `verified`. The signing secret is never returned here, only its
    `secretHint`.
    Nothing configured is 404 `webhook_not_configured`. Only your organization's service accounts can
    call it,
    with their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | Webhook]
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
) -> Problem | Webhook | None:
    """Get your organization's webhook

     Your organization's webhook: where events go, which ones, and whether it's verified. Deliveries go
    out only
    while it's both `enabled` and `verified`. The signing secret is never returned here, only its
    `secretHint`.
    Nothing configured is 404 `webhook_not_configured`. Only your organization's service accounts can
    call it,
    with their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | Webhook
    """

    return sync_detailed(
        client=client,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | Webhook]:
    """Get your organization's webhook

     Your organization's webhook: where events go, which ones, and whether it's verified. Deliveries go
    out only
    while it's both `enabled` and `verified`. The signing secret is never returned here, only its
    `secretHint`.
    Nothing configured is 404 `webhook_not_configured`. Only your organization's service accounts can
    call it,
    with their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | Webhook]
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
) -> Problem | Webhook | None:
    """Get your organization's webhook

     Your organization's webhook: where events go, which ones, and whether it's verified. Deliveries go
    out only
    while it's both `enabled` and `verified`. The signing secret is never returned here, only its
    `secretHint`.
    Nothing configured is 404 `webhook_not_configured`. Only your organization's service accounts can
    call it,
    with their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | Webhook
    """

    return (
        await asyncio_detailed(
            client=client,
            tamarind_version=tamarind_version,
        )
    ).parsed
