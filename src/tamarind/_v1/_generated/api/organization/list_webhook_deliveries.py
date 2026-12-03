from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.webhook_delivery_page import WebhookDeliveryPage
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    limit: int | Unset = UNSET,
    cursor: str | Unset = UNSET,
    search: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params["search"] = search

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/organization/webhook/deliveries",
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | WebhookDeliveryPage:
    if response.status_code == 200:
        response_200 = WebhookDeliveryPage.from_dict(response.json())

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
) -> Response[Problem | WebhookDeliveryPage]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = UNSET,
    cursor: str | Unset = UNSET,
    search: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookDeliveryPage]:
    """List your organization's webhook deliveries

     Every delivery to the webhook, newest first, with each attempt's answer, kept 90 days. `search`
    keeps those
    whose event, job name or status contains it (case-sensitive) across the whole history: a page reads
    at most
    10 batches, so a rare match can end a page short with a `nextCursor`. A cursor works only with the
    `search`
    it was made with. Only your organization's service accounts can call it, with their key or an OAuth
    token. A
    person's API key counts as a member here, so it's 403 `service_account_required`; an admin can
    manage the
    webhook in the app, under Organization, Webhooks. Behind the `webhook` flag (403
    `webhooks_not_enabled`).

    Args:
        limit (int | Unset): Default: 50.
        cursor (str | Unset):
        search (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookDeliveryPage]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        search=search,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = UNSET,
    cursor: str | Unset = UNSET,
    search: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookDeliveryPage | None:
    """List your organization's webhook deliveries

     Every delivery to the webhook, newest first, with each attempt's answer, kept 90 days. `search`
    keeps those
    whose event, job name or status contains it (case-sensitive) across the whole history: a page reads
    at most
    10 batches, so a rare match can end a page short with a `nextCursor`. A cursor works only with the
    `search`
    it was made with. Only your organization's service accounts can call it, with their key or an OAuth
    token. A
    person's API key counts as a member here, so it's 403 `service_account_required`; an admin can
    manage the
    webhook in the app, under Organization, Webhooks. Behind the `webhook` flag (403
    `webhooks_not_enabled`).

    Args:
        limit (int | Unset): Default: 50.
        cursor (str | Unset):
        search (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookDeliveryPage
    """

    return sync_detailed(
        client=client,
        limit=limit,
        cursor=cursor,
        search=search,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = UNSET,
    cursor: str | Unset = UNSET,
    search: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookDeliveryPage]:
    """List your organization's webhook deliveries

     Every delivery to the webhook, newest first, with each attempt's answer, kept 90 days. `search`
    keeps those
    whose event, job name or status contains it (case-sensitive) across the whole history: a page reads
    at most
    10 batches, so a rare match can end a page short with a `nextCursor`. A cursor works only with the
    `search`
    it was made with. Only your organization's service accounts can call it, with their key or an OAuth
    token. A
    person's API key counts as a member here, so it's 403 `service_account_required`; an admin can
    manage the
    webhook in the app, under Organization, Webhooks. Behind the `webhook` flag (403
    `webhooks_not_enabled`).

    Args:
        limit (int | Unset): Default: 50.
        cursor (str | Unset):
        search (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookDeliveryPage]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        search=search,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = UNSET,
    cursor: str | Unset = UNSET,
    search: str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookDeliveryPage | None:
    """List your organization's webhook deliveries

     Every delivery to the webhook, newest first, with each attempt's answer, kept 90 days. `search`
    keeps those
    whose event, job name or status contains it (case-sensitive) across the whole history: a page reads
    at most
    10 batches, so a rare match can end a page short with a `nextCursor`. A cursor works only with the
    `search`
    it was made with. Only your organization's service accounts can call it, with their key or an OAuth
    token. A
    person's API key counts as a member here, so it's 403 `service_account_required`; an admin can
    manage the
    webhook in the app, under Organization, Webhooks. Behind the `webhook` flag (403
    `webhooks_not_enabled`).

    Args:
        limit (int | Unset): Default: 50.
        cursor (str | Unset):
        search (str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookDeliveryPage
    """

    return (
        await asyncio_detailed(
            client=client,
            limit=limit,
            cursor=cursor,
            search=search,
            tamarind_version=tamarind_version,
        )
    ).parsed
