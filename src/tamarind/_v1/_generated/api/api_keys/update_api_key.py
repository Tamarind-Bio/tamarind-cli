from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.api_key import ApiKey
from ...models.problem import Problem
from ...models.update_api_key_request import UpdateApiKeyRequest
from ...types import UNSET, Response, Unset


def _get_kwargs(
    key_id: str,
    *,
    body: UpdateApiKeyRequest,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/api-keys/{key_id}".format(
            key_id=quote(str(key_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> ApiKey | Problem:
    if response.status_code == 200:
        response_200 = ApiKey.from_dict(response.json())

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
) -> Response[ApiKey | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    key_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateApiKeyRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[ApiKey | Problem]:
    r"""Rename an API key

     Renames a key you created with a person's key, or, for an organization admin, a service
    account's created key. Keys have no budget or expiry yet: a non-null `budget` or `expiresAt`
    is 422 `not_supported` at that field. A body without `name` renames nothing and returns the
    key. The original key and revoked keys can't be renamed: 409 `api_key_not_changeable`. A
    service account's key can't rename keys: 403 `org_admin_required`.

    Only when fine-grained keys are on for the account, this can also narrow `access`,
    `permissions` and `orgAdmin`; otherwise each field is refused as unknown, as today.
    These choices are saved but not yet applied when the key is used. Full access means every
    area and level, Read only means Read in every area, and Custom means its chosen pairs of
    area and level; the new pairs must be a subset of the old, and `orgAdmin` can only go from
    true to false. Custom access needs at least one permission; Write or Run adds Read, and
    areas with no level are left out. Broadening is 422 `validation_failed` with the message
    \"A key's permissions can only be narrowed. Make a new key for more access.\"

    Args:
        key_id (str):
        tamarind_version (str | Unset):
        body (UpdateApiKeyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ApiKey | Problem]
    """

    kwargs = _get_kwargs(
        key_id=key_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    key_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateApiKeyRequest,
    tamarind_version: str | Unset = UNSET,
) -> ApiKey | Problem | None:
    r"""Rename an API key

     Renames a key you created with a person's key, or, for an organization admin, a service
    account's created key. Keys have no budget or expiry yet: a non-null `budget` or `expiresAt`
    is 422 `not_supported` at that field. A body without `name` renames nothing and returns the
    key. The original key and revoked keys can't be renamed: 409 `api_key_not_changeable`. A
    service account's key can't rename keys: 403 `org_admin_required`.

    Only when fine-grained keys are on for the account, this can also narrow `access`,
    `permissions` and `orgAdmin`; otherwise each field is refused as unknown, as today.
    These choices are saved but not yet applied when the key is used. Full access means every
    area and level, Read only means Read in every area, and Custom means its chosen pairs of
    area and level; the new pairs must be a subset of the old, and `orgAdmin` can only go from
    true to false. Custom access needs at least one permission; Write or Run adds Read, and
    areas with no level are left out. Broadening is 422 `validation_failed` with the message
    \"A key's permissions can only be narrowed. Make a new key for more access.\"

    Args:
        key_id (str):
        tamarind_version (str | Unset):
        body (UpdateApiKeyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ApiKey | Problem
    """

    return sync_detailed(
        key_id=key_id,
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    key_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateApiKeyRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[ApiKey | Problem]:
    r"""Rename an API key

     Renames a key you created with a person's key, or, for an organization admin, a service
    account's created key. Keys have no budget or expiry yet: a non-null `budget` or `expiresAt`
    is 422 `not_supported` at that field. A body without `name` renames nothing and returns the
    key. The original key and revoked keys can't be renamed: 409 `api_key_not_changeable`. A
    service account's key can't rename keys: 403 `org_admin_required`.

    Only when fine-grained keys are on for the account, this can also narrow `access`,
    `permissions` and `orgAdmin`; otherwise each field is refused as unknown, as today.
    These choices are saved but not yet applied when the key is used. Full access means every
    area and level, Read only means Read in every area, and Custom means its chosen pairs of
    area and level; the new pairs must be a subset of the old, and `orgAdmin` can only go from
    true to false. Custom access needs at least one permission; Write or Run adds Read, and
    areas with no level are left out. Broadening is 422 `validation_failed` with the message
    \"A key's permissions can only be narrowed. Make a new key for more access.\"

    Args:
        key_id (str):
        tamarind_version (str | Unset):
        body (UpdateApiKeyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ApiKey | Problem]
    """

    kwargs = _get_kwargs(
        key_id=key_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    key_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UpdateApiKeyRequest,
    tamarind_version: str | Unset = UNSET,
) -> ApiKey | Problem | None:
    r"""Rename an API key

     Renames a key you created with a person's key, or, for an organization admin, a service
    account's created key. Keys have no budget or expiry yet: a non-null `budget` or `expiresAt`
    is 422 `not_supported` at that field. A body without `name` renames nothing and returns the
    key. The original key and revoked keys can't be renamed: 409 `api_key_not_changeable`. A
    service account's key can't rename keys: 403 `org_admin_required`.

    Only when fine-grained keys are on for the account, this can also narrow `access`,
    `permissions` and `orgAdmin`; otherwise each field is refused as unknown, as today.
    These choices are saved but not yet applied when the key is used. Full access means every
    area and level, Read only means Read in every area, and Custom means its chosen pairs of
    area and level; the new pairs must be a subset of the old, and `orgAdmin` can only go from
    true to false. Custom access needs at least one permission; Write or Run adds Read, and
    areas with no level are left out. Broadening is 422 `validation_failed` with the message
    \"A key's permissions can only be narrowed. Make a new key for more access.\"

    Args:
        key_id (str):
        tamarind_version (str | Unset):
        body (UpdateApiKeyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ApiKey | Problem
    """

    return (
        await asyncio_detailed(
            key_id=key_id,
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
