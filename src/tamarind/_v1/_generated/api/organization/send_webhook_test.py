from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.webhook_test import WebhookTest
from ...models.webhook_test_request import WebhookTestRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: WebhookTestRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/organization/webhook/test",
    }

    if not isinstance(body, Unset):
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | WebhookTest:
    if response.status_code == 200:
        response_200 = WebhookTest.from_dict(response.json())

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
) -> Response[Problem | WebhookTest]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: WebhookTestRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookTest]:
    """Send a test event to your organization's webhook

     Sends a signed sample event with `Test: true`: `job.completed`, `batch.completed` or
    `pipeline.run.completed`, by `kind` (default `job`). It's sent whether or not the webhook is enabled
    or
    verified, and it's listed in the deliveries with `isTest: true`. The result is what the endpoint
    answered.
    `expectedRev` refuses it (409 `webhook_changed`) if the webhook changed since you read it. Nothing
    configured is 404 `webhook_not_configured`. Only your organization's service accounts can call it,
    with
    their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):
        body (WebhookTestRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookTest]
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
    body: WebhookTestRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookTest | None:
    """Send a test event to your organization's webhook

     Sends a signed sample event with `Test: true`: `job.completed`, `batch.completed` or
    `pipeline.run.completed`, by `kind` (default `job`). It's sent whether or not the webhook is enabled
    or
    verified, and it's listed in the deliveries with `isTest: true`. The result is what the endpoint
    answered.
    `expectedRev` refuses it (409 `webhook_changed`) if the webhook changed since you read it. Nothing
    configured is 404 `webhook_not_configured`. Only your organization's service accounts can call it,
    with
    their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):
        body (WebhookTestRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookTest
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: WebhookTestRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | WebhookTest]:
    """Send a test event to your organization's webhook

     Sends a signed sample event with `Test: true`: `job.completed`, `batch.completed` or
    `pipeline.run.completed`, by `kind` (default `job`). It's sent whether or not the webhook is enabled
    or
    verified, and it's listed in the deliveries with `isTest: true`. The result is what the endpoint
    answered.
    `expectedRev` refuses it (409 `webhook_changed`) if the webhook changed since you read it. Nothing
    configured is 404 `webhook_not_configured`. Only your organization's service accounts can call it,
    with
    their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):
        body (WebhookTestRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | WebhookTest]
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
    body: WebhookTestRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Problem | WebhookTest | None:
    """Send a test event to your organization's webhook

     Sends a signed sample event with `Test: true`: `job.completed`, `batch.completed` or
    `pipeline.run.completed`, by `kind` (default `job`). It's sent whether or not the webhook is enabled
    or
    verified, and it's listed in the deliveries with `isTest: true`. The result is what the endpoint
    answered.
    `expectedRev` refuses it (409 `webhook_changed`) if the webhook changed since you read it. Nothing
    configured is 404 `webhook_not_configured`. Only your organization's service accounts can call it,
    with
    their key or an OAuth token. A person's API key counts as a member here, so it's 403
    `service_account_required`; an admin can manage the webhook in the app, under Organization,
    Webhooks. Behind
    the `webhook` flag (403 `webhooks_not_enabled`).

    Args:
        tamarind_version (str | Unset):
        body (WebhookTestRequest | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | WebhookTest
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
