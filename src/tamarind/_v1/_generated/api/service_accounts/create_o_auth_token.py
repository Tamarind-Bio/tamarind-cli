from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.o_auth_error import OAuthError
from ...models.o_auth_token import OAuthToken
from ...models.o_auth_token_request import OAuthTokenRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: OAuthTokenRequest | OAuthTokenRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/oauth/token",
    }

    if isinstance(body, OAuthTokenRequest):
        _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, OAuthTokenRequest):
        _kwargs["data"] = body.to_dict()

        headers["Content-Type"] = "application/x-www-form-urlencoded"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> OAuthError | OAuthToken | None:
    if response.status_code == 200:
        response_200 = OAuthToken.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = OAuthError.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = OAuthError.from_dict(response.json())

        return response_401

    if response.status_code == 404:
        response_404 = OAuthError.from_dict(response.json())

        return response_404

    if response.status_code == 429:
        response_429 = OAuthError.from_dict(response.json())

        return response_429

    if response.status_code == 500:
        response_500 = OAuthError.from_dict(response.json())

        return response_500

    if response.status_code == 503:
        response_503 = OAuthError.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[OAuthError | OAuthToken]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: OAuthTokenRequest | OAuthTokenRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[OAuthError | OAuthToken]:
    """Get an access token for a service account

     Trades a service account's client ID (its `id`) and one of its client secrets, or a key of a service
    account
    that has keys, for an access token that works for one hour wherever a key does (`Authorization:
    Bearer
    <token>` or `x-api-key: <token>`). This is OAuth 2.0's client credentials grant (RFC 6749 section
    4.4): send
    `grant_type=client_credentials` as a form or JSON body, with the client ID and secret as HTTP Basic
    (each
    half form-encoded) or as the body's `client_id` and `client_secret`, not both. It takes no API key,
    and a
    Bearer credential is refused (401 `invalid_client`): a token can't be traded for the next one.
    Errors are
    OAuth's JSON (`error`, `error_description`), not problem documents. Every bad client gets the same
    401
    `invalid_client`. While client credentials are off for the account's organization, the answer is 404
    `not_found`. Limits: 300 requests in 10 minutes from one network (counted before the secret is
    checked) and
    600 tokens an hour for one account, shared with the website's address; over either, 429 `slow_down`
    with
    `Retry-After`. Get a new token about a minute before `expires_in` runs out, and once on a 401. Only
    `client_credentials` is taken here; the CLI's device login keeps using the website's address. A body
    over
    16 KB is 400 `invalid_request`. An unknown `Tamarind-Version` is 400 `unsupported_version`, a
    problem
    document, as on every operation.

    Args:
        tamarind_version (str | Unset):
        body (OAuthTokenRequest):
        body (OAuthTokenRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OAuthError | OAuthToken]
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
    client: AuthenticatedClient,
    body: OAuthTokenRequest | OAuthTokenRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> OAuthError | OAuthToken | None:
    """Get an access token for a service account

     Trades a service account's client ID (its `id`) and one of its client secrets, or a key of a service
    account
    that has keys, for an access token that works for one hour wherever a key does (`Authorization:
    Bearer
    <token>` or `x-api-key: <token>`). This is OAuth 2.0's client credentials grant (RFC 6749 section
    4.4): send
    `grant_type=client_credentials` as a form or JSON body, with the client ID and secret as HTTP Basic
    (each
    half form-encoded) or as the body's `client_id` and `client_secret`, not both. It takes no API key,
    and a
    Bearer credential is refused (401 `invalid_client`): a token can't be traded for the next one.
    Errors are
    OAuth's JSON (`error`, `error_description`), not problem documents. Every bad client gets the same
    401
    `invalid_client`. While client credentials are off for the account's organization, the answer is 404
    `not_found`. Limits: 300 requests in 10 minutes from one network (counted before the secret is
    checked) and
    600 tokens an hour for one account, shared with the website's address; over either, 429 `slow_down`
    with
    `Retry-After`. Get a new token about a minute before `expires_in` runs out, and once on a 401. Only
    `client_credentials` is taken here; the CLI's device login keeps using the website's address. A body
    over
    16 KB is 400 `invalid_request`. An unknown `Tamarind-Version` is 400 `unsupported_version`, a
    problem
    document, as on every operation.

    Args:
        tamarind_version (str | Unset):
        body (OAuthTokenRequest):
        body (OAuthTokenRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OAuthError | OAuthToken
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: OAuthTokenRequest | OAuthTokenRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[OAuthError | OAuthToken]:
    """Get an access token for a service account

     Trades a service account's client ID (its `id`) and one of its client secrets, or a key of a service
    account
    that has keys, for an access token that works for one hour wherever a key does (`Authorization:
    Bearer
    <token>` or `x-api-key: <token>`). This is OAuth 2.0's client credentials grant (RFC 6749 section
    4.4): send
    `grant_type=client_credentials` as a form or JSON body, with the client ID and secret as HTTP Basic
    (each
    half form-encoded) or as the body's `client_id` and `client_secret`, not both. It takes no API key,
    and a
    Bearer credential is refused (401 `invalid_client`): a token can't be traded for the next one.
    Errors are
    OAuth's JSON (`error`, `error_description`), not problem documents. Every bad client gets the same
    401
    `invalid_client`. While client credentials are off for the account's organization, the answer is 404
    `not_found`. Limits: 300 requests in 10 minutes from one network (counted before the secret is
    checked) and
    600 tokens an hour for one account, shared with the website's address; over either, 429 `slow_down`
    with
    `Retry-After`. Get a new token about a minute before `expires_in` runs out, and once on a 401. Only
    `client_credentials` is taken here; the CLI's device login keeps using the website's address. A body
    over
    16 KB is 400 `invalid_request`. An unknown `Tamarind-Version` is 400 `unsupported_version`, a
    problem
    document, as on every operation.

    Args:
        tamarind_version (str | Unset):
        body (OAuthTokenRequest):
        body (OAuthTokenRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[OAuthError | OAuthToken]
    """

    kwargs = _get_kwargs(
        body=body,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: OAuthTokenRequest | OAuthTokenRequest | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> OAuthError | OAuthToken | None:
    """Get an access token for a service account

     Trades a service account's client ID (its `id`) and one of its client secrets, or a key of a service
    account
    that has keys, for an access token that works for one hour wherever a key does (`Authorization:
    Bearer
    <token>` or `x-api-key: <token>`). This is OAuth 2.0's client credentials grant (RFC 6749 section
    4.4): send
    `grant_type=client_credentials` as a form or JSON body, with the client ID and secret as HTTP Basic
    (each
    half form-encoded) or as the body's `client_id` and `client_secret`, not both. It takes no API key,
    and a
    Bearer credential is refused (401 `invalid_client`): a token can't be traded for the next one.
    Errors are
    OAuth's JSON (`error`, `error_description`), not problem documents. Every bad client gets the same
    401
    `invalid_client`. While client credentials are off for the account's organization, the answer is 404
    `not_found`. Limits: 300 requests in 10 minutes from one network (counted before the secret is
    checked) and
    600 tokens an hour for one account, shared with the website's address; over either, 429 `slow_down`
    with
    `Retry-After`. Get a new token about a minute before `expires_in` runs out, and once on a 401. Only
    `client_credentials` is taken here; the CLI's device login keeps using the website's address. A body
    over
    16 KB is 400 `invalid_request`. An unknown `Tamarind-Version` is 400 `unsupported_version`, a
    problem
    document, as on every operation.

    Args:
        tamarind_version (str | Unset):
        body (OAuthTokenRequest):
        body (OAuthTokenRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        OAuthError | OAuthToken
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
