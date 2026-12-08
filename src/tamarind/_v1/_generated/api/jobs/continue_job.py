from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.continue_job_body import ContinueJobBody
from ...models.problem import Problem
from ...models.submitted_batch import SubmittedBatch
from ...models.submitted_job import SubmittedJob
from ...types import UNSET, Response, Unset


def _get_kwargs(
    job_id: str,
    *,
    body: ContinueJobBody,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/jobs/{job_id}/continue".format(
            job_id=quote(str(job_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Problem | SubmittedBatch | SubmittedJob:
    if response.status_code == 201:
        response_201 = SubmittedJob.from_dict(response.json())

        return response_201

    if response.status_code == 202:
        response_202 = SubmittedBatch.from_dict(response.json())

        return response_202

    if response.status_code == 400:
        response_400 = Problem.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Problem.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = Problem.from_dict(response.json())

        return response_402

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

    response_default = Problem.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Problem | SubmittedBatch | SubmittedJob]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    job_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ContinueJobBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SubmittedBatch | SubmittedJob]:
    """Start a new job that continues a finished one

     Runs a finished job for longer, as the app's Continue Running does: a NEW job of the same tool,
    with the source's settings and project, whose run-length setting is `amount` (the additional
    amount, not the new total). A molecular dynamics job picks up from its final frame, a free-energy
    job adds repeats and pools them with the source's, and a design job keeps searching. The new job
    is named after the source with a `-continued-` suffix and its settings carry `_continueFrom`
    naming the source. Answers 201 with the new job `In Queue`; poll it with `getJob` as usual. A
    free-energy tool that splits into a batch answers 202 with the batch, as `submitJob` does. A
    continued job can be continued again.

    Takes a `job_` id, or the `batch_` id of a free-energy job that fanned out; a `run_` id is 404.
    `amount` is in the unit of the tool's run-length setting:

    | Tool | Setting | Unit |
    | --- | --- | --- |
    | `openmm`, `md-openmm` | `productionTime` | ns |
    | `gromacs`, `membrane-gromacs` | `simulationTime` | ns |
    | `bindcraft2`, `bindcraft`, `freebindcraft`, `bindome-bindcraft`, `germinal`, `opengerminal` |
    `maxRunTime` | hours |
    | `rbfe`, `membrane-rbfe`, `abfe`, `openfe` | `protocolRepeats` | repeats (a whole number, at least
    2) |

    `openmm`, `md-openmm`, `gromacs`, `membrane-gromacs`, `bindcraft2` and the free-energy tools restore
    the
    source's saved final state, so only a job that finished after the tool started saving it can be
    continued. The other design tools rerun the source's settings with new seeds, so any `Complete`
    job of theirs can be.

    Everything a submit checks runs again for the new job (tool access, the setting's bounds, free
    tier caps, the queue limit and your budgets), so it can answer what `submitJob` answers. Also:

    - 404 `not_found`: no job or batch of yours with this id.
    - 409 `job_not_finished`: the job isn't `Complete`.
    - 422 `validation_failed`: `amount` is out of range (`out_of_range` at `/amount`); the tool
      can't be continued (`not_continuable`); the job saved no final state to continue from
      (`no_saved_state`); its stored settings couldn't be read (`settings_unreadable`); or a
      molecule its settings read is no longer yours (`not_owned`).

    There's no `Idempotency-Key`: repeating the request starts another continuation.

    Args:
        job_id (str):
        tamarind_version (str | Unset):
        body (ContinueJobBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SubmittedBatch | SubmittedJob]
    """

    kwargs = _get_kwargs(
        job_id=job_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    job_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ContinueJobBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SubmittedBatch | SubmittedJob | None:
    """Start a new job that continues a finished one

     Runs a finished job for longer, as the app's Continue Running does: a NEW job of the same tool,
    with the source's settings and project, whose run-length setting is `amount` (the additional
    amount, not the new total). A molecular dynamics job picks up from its final frame, a free-energy
    job adds repeats and pools them with the source's, and a design job keeps searching. The new job
    is named after the source with a `-continued-` suffix and its settings carry `_continueFrom`
    naming the source. Answers 201 with the new job `In Queue`; poll it with `getJob` as usual. A
    free-energy tool that splits into a batch answers 202 with the batch, as `submitJob` does. A
    continued job can be continued again.

    Takes a `job_` id, or the `batch_` id of a free-energy job that fanned out; a `run_` id is 404.
    `amount` is in the unit of the tool's run-length setting:

    | Tool | Setting | Unit |
    | --- | --- | --- |
    | `openmm`, `md-openmm` | `productionTime` | ns |
    | `gromacs`, `membrane-gromacs` | `simulationTime` | ns |
    | `bindcraft2`, `bindcraft`, `freebindcraft`, `bindome-bindcraft`, `germinal`, `opengerminal` |
    `maxRunTime` | hours |
    | `rbfe`, `membrane-rbfe`, `abfe`, `openfe` | `protocolRepeats` | repeats (a whole number, at least
    2) |

    `openmm`, `md-openmm`, `gromacs`, `membrane-gromacs`, `bindcraft2` and the free-energy tools restore
    the
    source's saved final state, so only a job that finished after the tool started saving it can be
    continued. The other design tools rerun the source's settings with new seeds, so any `Complete`
    job of theirs can be.

    Everything a submit checks runs again for the new job (tool access, the setting's bounds, free
    tier caps, the queue limit and your budgets), so it can answer what `submitJob` answers. Also:

    - 404 `not_found`: no job or batch of yours with this id.
    - 409 `job_not_finished`: the job isn't `Complete`.
    - 422 `validation_failed`: `amount` is out of range (`out_of_range` at `/amount`); the tool
      can't be continued (`not_continuable`); the job saved no final state to continue from
      (`no_saved_state`); its stored settings couldn't be read (`settings_unreadable`); or a
      molecule its settings read is no longer yours (`not_owned`).

    There's no `Idempotency-Key`: repeating the request starts another continuation.

    Args:
        job_id (str):
        tamarind_version (str | Unset):
        body (ContinueJobBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SubmittedBatch | SubmittedJob
    """

    return sync_detailed(
        job_id=job_id,
        client=client,
        body=body,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    job_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ContinueJobBody,
    tamarind_version: str | Unset = UNSET,
) -> Response[Problem | SubmittedBatch | SubmittedJob]:
    """Start a new job that continues a finished one

     Runs a finished job for longer, as the app's Continue Running does: a NEW job of the same tool,
    with the source's settings and project, whose run-length setting is `amount` (the additional
    amount, not the new total). A molecular dynamics job picks up from its final frame, a free-energy
    job adds repeats and pools them with the source's, and a design job keeps searching. The new job
    is named after the source with a `-continued-` suffix and its settings carry `_continueFrom`
    naming the source. Answers 201 with the new job `In Queue`; poll it with `getJob` as usual. A
    free-energy tool that splits into a batch answers 202 with the batch, as `submitJob` does. A
    continued job can be continued again.

    Takes a `job_` id, or the `batch_` id of a free-energy job that fanned out; a `run_` id is 404.
    `amount` is in the unit of the tool's run-length setting:

    | Tool | Setting | Unit |
    | --- | --- | --- |
    | `openmm`, `md-openmm` | `productionTime` | ns |
    | `gromacs`, `membrane-gromacs` | `simulationTime` | ns |
    | `bindcraft2`, `bindcraft`, `freebindcraft`, `bindome-bindcraft`, `germinal`, `opengerminal` |
    `maxRunTime` | hours |
    | `rbfe`, `membrane-rbfe`, `abfe`, `openfe` | `protocolRepeats` | repeats (a whole number, at least
    2) |

    `openmm`, `md-openmm`, `gromacs`, `membrane-gromacs`, `bindcraft2` and the free-energy tools restore
    the
    source's saved final state, so only a job that finished after the tool started saving it can be
    continued. The other design tools rerun the source's settings with new seeds, so any `Complete`
    job of theirs can be.

    Everything a submit checks runs again for the new job (tool access, the setting's bounds, free
    tier caps, the queue limit and your budgets), so it can answer what `submitJob` answers. Also:

    - 404 `not_found`: no job or batch of yours with this id.
    - 409 `job_not_finished`: the job isn't `Complete`.
    - 422 `validation_failed`: `amount` is out of range (`out_of_range` at `/amount`); the tool
      can't be continued (`not_continuable`); the job saved no final state to continue from
      (`no_saved_state`); its stored settings couldn't be read (`settings_unreadable`); or a
      molecule its settings read is no longer yours (`not_owned`).

    There's no `Idempotency-Key`: repeating the request starts another continuation.

    Args:
        job_id (str):
        tamarind_version (str | Unset):
        body (ContinueJobBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Problem | SubmittedBatch | SubmittedJob]
    """

    kwargs = _get_kwargs(
        job_id=job_id,
        body=body,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    job_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ContinueJobBody,
    tamarind_version: str | Unset = UNSET,
) -> Problem | SubmittedBatch | SubmittedJob | None:
    """Start a new job that continues a finished one

     Runs a finished job for longer, as the app's Continue Running does: a NEW job of the same tool,
    with the source's settings and project, whose run-length setting is `amount` (the additional
    amount, not the new total). A molecular dynamics job picks up from its final frame, a free-energy
    job adds repeats and pools them with the source's, and a design job keeps searching. The new job
    is named after the source with a `-continued-` suffix and its settings carry `_continueFrom`
    naming the source. Answers 201 with the new job `In Queue`; poll it with `getJob` as usual. A
    free-energy tool that splits into a batch answers 202 with the batch, as `submitJob` does. A
    continued job can be continued again.

    Takes a `job_` id, or the `batch_` id of a free-energy job that fanned out; a `run_` id is 404.
    `amount` is in the unit of the tool's run-length setting:

    | Tool | Setting | Unit |
    | --- | --- | --- |
    | `openmm`, `md-openmm` | `productionTime` | ns |
    | `gromacs`, `membrane-gromacs` | `simulationTime` | ns |
    | `bindcraft2`, `bindcraft`, `freebindcraft`, `bindome-bindcraft`, `germinal`, `opengerminal` |
    `maxRunTime` | hours |
    | `rbfe`, `membrane-rbfe`, `abfe`, `openfe` | `protocolRepeats` | repeats (a whole number, at least
    2) |

    `openmm`, `md-openmm`, `gromacs`, `membrane-gromacs`, `bindcraft2` and the free-energy tools restore
    the
    source's saved final state, so only a job that finished after the tool started saving it can be
    continued. The other design tools rerun the source's settings with new seeds, so any `Complete`
    job of theirs can be.

    Everything a submit checks runs again for the new job (tool access, the setting's bounds, free
    tier caps, the queue limit and your budgets), so it can answer what `submitJob` answers. Also:

    - 404 `not_found`: no job or batch of yours with this id.
    - 409 `job_not_finished`: the job isn't `Complete`.
    - 422 `validation_failed`: `amount` is out of range (`out_of_range` at `/amount`); the tool
      can't be continued (`not_continuable`); the job saved no final state to continue from
      (`no_saved_state`); its stored settings couldn't be read (`settings_unreadable`); or a
      molecule its settings read is no longer yours (`not_owned`).

    There's no `Idempotency-Key`: repeating the request starts another continuation.

    Args:
        job_id (str):
        tamarind_version (str | Unset):
        body (ContinueJobBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Problem | SubmittedBatch | SubmittedJob
    """

    return (
        await asyncio_detailed(
            job_id=job_id,
            client=client,
            body=body,
            tamarind_version=tamarind_version,
        )
    ).parsed
