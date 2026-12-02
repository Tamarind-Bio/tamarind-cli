from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.set_webhook_request import SetWebhookRequest
from ...models.webhook_with_secret import WebhookWithSecret
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: SetWebhookRequest,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/organization/webhook",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | WebhookWithSecret:
    if response.status_code == 200:
        response_200 = WebhookWithSecret.from_dict(response.json())

        return response_200

    if response.status_code == 201:
        response_201 = WebhookWithSecret.from_dict(response.json())

        return response_201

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
) -> Response[Problem | WebhookWithSecret]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: SetWebhookRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookWithSecret]:
    """Set your organization's webhook

     Creates or replaces the webhook (one per organization). `url` must be https, on a public address; a
    host
    that doesn't resolve, or resolves to any address that isn't public, gets one reason that names
    neither. `events`
    are deduplicated in order. Without `secret`, the first save generates one and returns it in
    `secret`, this
    once; later saves keep it and return null (rotate it to get a new one). A `secret` you send is used
    as is
    and not returned. Changing `url` or the secret sets `verified` to false, so verify the endpoint
    again before
    events go out. Send the `rev` you read as `expectedRev` to refuse the save (409 `webhook_changed`)
    if the
    webhook changed since; an empty `expectedRev` means it must not exist yet; without one, a save
    replaces whatever is there, and is 409 only if another save lands at the same moment.
    201 with `Location` when this save created it, 200 when it replaced it. No `Idempotency-Key`: a
    retried
    first save after a lost answer keeps the secret it generated and doesn't return it again, so rotate
    it. Only
    your organization's service accounts can call it, with their key or an OAuth token. A person's API
    key
    counts as a member here, so it's 403 `service_account_required`; an admin can manage the webhook in
    the app,
    under Organization, Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`). The webhook is
    kept
    on the organization's record, which holds at most 400 KB, so a `secret`, `url` and `tools` too large
    to fit
    there are refused with 413 `payload_too_large` and nothing is saved. A secret takes about 4/3 of its
    length
    once encrypted.

    Args:
        tamarind_version (str | Unset):
        body (SetWebhookRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookWithSecret]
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
    body: SetWebhookRequest,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookWithSecret | None:
    """Set your organization's webhook

     Creates or replaces the webhook (one per organization). `url` must be https, on a public address; a
    host
    that doesn't resolve, or resolves to any address that isn't public, gets one reason that names
    neither. `events`
    are deduplicated in order. Without `secret`, the first save generates one and returns it in
    `secret`, this
    once; later saves keep it and return null (rotate it to get a new one). A `secret` you send is used
    as is
    and not returned. Changing `url` or the secret sets `verified` to false, so verify the endpoint
    again before
    events go out. Send the `rev` you read as `expectedRev` to refuse the save (409 `webhook_changed`)
    if the
    webhook changed since; an empty `expectedRev` means it must not exist yet; without one, a save
    replaces whatever is there, and is 409 only if another save lands at the same moment.
    201 with `Location` when this save created it, 200 when it replaced it. No `Idempotency-Key`: a
    retried
    first save after a lost answer keeps the secret it generated and doesn't return it again, so rotate
    it. Only
    your organization's service accounts can call it, with their key or an OAuth token. A person's API
    key
    counts as a member here, so it's 403 `service_account_required`; an admin can manage the webhook in
    the app,
    under Organization, Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`). The webhook is
    kept
    on the organization's record, which holds at most 400 KB, so a `secret`, `url` and `tools` too large
    to fit
    there are refused with 413 `payload_too_large` and nothing is saved. A secret takes about 4/3 of its
    length
    once encrypted.

    Args:
        tamarind_version (str | Unset):
        body (SetWebhookRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookWithSecret
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: SetWebhookRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookWithSecret]:
    """Set your organization's webhook

     Creates or replaces the webhook (one per organization). `url` must be https, on a public address; a
    host
    that doesn't resolve, or resolves to any address that isn't public, gets one reason that names
    neither. `events`
    are deduplicated in order. Without `secret`, the first save generates one and returns it in
    `secret`, this
    once; later saves keep it and return null (rotate it to get a new one). A `secret` you send is used
    as is
    and not returned. Changing `url` or the secret sets `verified` to false, so verify the endpoint
    again before
    events go out. Send the `rev` you read as `expectedRev` to refuse the save (409 `webhook_changed`)
    if the
    webhook changed since; an empty `expectedRev` means it must not exist yet; without one, a save
    replaces whatever is there, and is 409 only if another save lands at the same moment.
    201 with `Location` when this save created it, 200 when it replaced it. No `Idempotency-Key`: a
    retried
    first save after a lost answer keeps the secret it generated and doesn't return it again, so rotate
    it. Only
    your organization's service accounts can call it, with their key or an OAuth token. A person's API
    key
    counts as a member here, so it's 403 `service_account_required`; an admin can manage the webhook in
    the app,
    under Organization, Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`). The webhook is
    kept
    on the organization's record, which holds at most 400 KB, so a `secret`, `url` and `tools` too large
    to fit
    there are refused with 413 `payload_too_large` and nothing is saved. A secret takes about 4/3 of its
    length
    once encrypted.

    Args:
        tamarind_version (str | Unset):
        body (SetWebhookRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookWithSecret]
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
    body: SetWebhookRequest,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookWithSecret | None:
    """Set your organization's webhook

     Creates or replaces the webhook (one per organization). `url` must be https, on a public address; a
    host
    that doesn't resolve, or resolves to any address that isn't public, gets one reason that names
    neither. `events`
    are deduplicated in order. Without `secret`, the first save generates one and returns it in
    `secret`, this
    once; later saves keep it and return null (rotate it to get a new one). A `secret` you send is used
    as is
    and not returned. Changing `url` or the secret sets `verified` to false, so verify the endpoint
    again before
    events go out. Send the `rev` you read as `expectedRev` to refuse the save (409 `webhook_changed`)
    if the
    webhook changed since; an empty `expectedRev` means it must not exist yet; without one, a save
    replaces whatever is there, and is 409 only if another save lands at the same moment.
    201 with `Location` when this save created it, 200 when it replaced it. No `Idempotency-Key`: a
    retried
    first save after a lost answer keeps the secret it generated and doesn't return it again, so rotate
    it. Only
    your organization's service accounts can call it, with their key or an OAuth token. A person's API
    key
    counts as a member here, so it's 403 `service_account_required`; an admin can manage the webhook in
    the app,
    under Organization, Webhooks. Behind the `webhook` flag (403 `webhooks_not_enabled`). The webhook is
    kept
    on the organization's record, which holds at most 400 KB, so a `secret`, `url` and `tools` too large
    to fit
    there are refused with 413 `payload_too_large` and nothing is saved. A secret takes about 4/3 of its
    length
    once encrypted.

    Args:
        tamarind_version (str | Unset):
        body (SetWebhookRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookWithSecret
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
