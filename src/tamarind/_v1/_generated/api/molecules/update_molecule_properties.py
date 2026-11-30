from http import HTTPStatus
from typing import Any

import httpx

from ...client import AuthenticatedClient, Client
from ...models.problem import Problem
from ...models.update_molecule_properties_request import UpdateMoleculePropertiesRequest
from ...models.update_molecule_properties_response import UpdateMoleculePropertiesResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: UpdateMoleculePropertiesRequest,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/molecules/properties",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | UpdateMoleculePropertiesResponse:
    if response.status_code == 200:
        response_200 = UpdateMoleculePropertiesResponse.from_dict(response.json())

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
) -> Response[Problem | UpdateMoleculePropertiesResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateMoleculePropertiesRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | UpdateMoleculePropertiesResponse]:
    r"""Update Molecule Properties

     Merge different properties into many molecules, e.g. wet-lab results for a group: up to 5,000
    items and 10 MiB per request.

    Name each molecule by `moleculeId`, or by `name` within `groupId`. Keys you send are added or
    overwritten, a key set to `null` is removed, keys you leave out are untouched; tool scores
    aren't editable here. Items are written or refused one by one, never all-or-nothing: the
    response counts the molecules written and lists, by position in `items`, those not found,
    refused (with the reason) or named ambiguously. Items naming the same molecule are merged into
    one write and share its outcome.

    An unknown `groupId`, or another organization's, is 404 `molecule_group_not_found`. Where your
    organization hides members' data from each other, a coworker's group answers the same way, and
    a coworker's molecule named by `moleculeId` comes back in `notFound`. A name without
    `groupId`, an item with both keys or neither, a `groupId` that isn't a UUID, no items or more
    than 5,000, NaN or Infinity in `properties`, or a field the body doesn't define is 422
    `validation_failed`. A body over the gateway's 10 MiB (`maxRequestBytes` on `getMe`) is the
    gateway's own 413, not a Problem (see \"Errors\" above). For one molecule, `updateMoleculeMetadata`
    merges `properties` the same way.

    Args:
        tamarind_version (str | Unset):
        body (UpdateMoleculePropertiesRequest): Body for `PATCH /molecules/properties`: different
            properties for many molecules in one request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | UpdateMoleculePropertiesResponse]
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
    body: UpdateMoleculePropertiesRequest,
    tamarind_version: str | Unset = UNSET,
) -> Problem | UpdateMoleculePropertiesResponse | None:
    r"""Update Molecule Properties

     Merge different properties into many molecules, e.g. wet-lab results for a group: up to 5,000
    items and 10 MiB per request.

    Name each molecule by `moleculeId`, or by `name` within `groupId`. Keys you send are added or
    overwritten, a key set to `null` is removed, keys you leave out are untouched; tool scores
    aren't editable here. Items are written or refused one by one, never all-or-nothing: the
    response counts the molecules written and lists, by position in `items`, those not found,
    refused (with the reason) or named ambiguously. Items naming the same molecule are merged into
    one write and share its outcome.

    An unknown `groupId`, or another organization's, is 404 `molecule_group_not_found`. Where your
    organization hides members' data from each other, a coworker's group answers the same way, and
    a coworker's molecule named by `moleculeId` comes back in `notFound`. A name without
    `groupId`, an item with both keys or neither, a `groupId` that isn't a UUID, no items or more
    than 5,000, NaN or Infinity in `properties`, or a field the body doesn't define is 422
    `validation_failed`. A body over the gateway's 10 MiB (`maxRequestBytes` on `getMe`) is the
    gateway's own 413, not a Problem (see \"Errors\" above). For one molecule, `updateMoleculeMetadata`
    merges `properties` the same way.

    Args:
        tamarind_version (str | Unset):
        body (UpdateMoleculePropertiesRequest): Body for `PATCH /molecules/properties`: different
            properties for many molecules in one request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | UpdateMoleculePropertiesResponse
    """

    return sync_detailed(
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: UpdateMoleculePropertiesRequest,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | UpdateMoleculePropertiesResponse]:
    r"""Update Molecule Properties

     Merge different properties into many molecules, e.g. wet-lab results for a group: up to 5,000
    items and 10 MiB per request.

    Name each molecule by `moleculeId`, or by `name` within `groupId`. Keys you send are added or
    overwritten, a key set to `null` is removed, keys you leave out are untouched; tool scores
    aren't editable here. Items are written or refused one by one, never all-or-nothing: the
    response counts the molecules written and lists, by position in `items`, those not found,
    refused (with the reason) or named ambiguously. Items naming the same molecule are merged into
    one write and share its outcome.

    An unknown `groupId`, or another organization's, is 404 `molecule_group_not_found`. Where your
    organization hides members' data from each other, a coworker's group answers the same way, and
    a coworker's molecule named by `moleculeId` comes back in `notFound`. A name without
    `groupId`, an item with both keys or neither, a `groupId` that isn't a UUID, no items or more
    than 5,000, NaN or Infinity in `properties`, or a field the body doesn't define is 422
    `validation_failed`. A body over the gateway's 10 MiB (`maxRequestBytes` on `getMe`) is the
    gateway's own 413, not a Problem (see \"Errors\" above). For one molecule, `updateMoleculeMetadata`
    merges `properties` the same way.

    Args:
        tamarind_version (str | Unset):
        body (UpdateMoleculePropertiesRequest): Body for `PATCH /molecules/properties`: different
            properties for many molecules in one request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | UpdateMoleculePropertiesResponse]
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
    body: UpdateMoleculePropertiesRequest,
    tamarind_version: str | Unset = UNSET,
) -> Problem | UpdateMoleculePropertiesResponse | None:
    r"""Update Molecule Properties

     Merge different properties into many molecules, e.g. wet-lab results for a group: up to 5,000
    items and 10 MiB per request.

    Name each molecule by `moleculeId`, or by `name` within `groupId`. Keys you send are added or
    overwritten, a key set to `null` is removed, keys you leave out are untouched; tool scores
    aren't editable here. Items are written or refused one by one, never all-or-nothing: the
    response counts the molecules written and lists, by position in `items`, those not found,
    refused (with the reason) or named ambiguously. Items naming the same molecule are merged into
    one write and share its outcome.

    An unknown `groupId`, or another organization's, is 404 `molecule_group_not_found`. Where your
    organization hides members' data from each other, a coworker's group answers the same way, and
    a coworker's molecule named by `moleculeId` comes back in `notFound`. A name without
    `groupId`, an item with both keys or neither, a `groupId` that isn't a UUID, no items or more
    than 5,000, NaN or Infinity in `properties`, or a field the body doesn't define is 422
    `validation_failed`. A body over the gateway's 10 MiB (`maxRequestBytes` on `getMe`) is the
    gateway's own 413, not a Problem (see \"Errors\" above). For one molecule, `updateMoleculeMetadata`
    merges `properties` the same way.

    Args:
        tamarind_version (str | Unset):
        body (UpdateMoleculePropertiesRequest): Body for `PATCH /molecules/properties`: different
            properties for many molecules in one request.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | UpdateMoleculePropertiesResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
