from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ...client import AuthenticatedClient, Client
from ...models.benchmark_results import BenchmarkResults
from ...models.problem import Problem
from ...types import UNSET, Response, Unset


def _get_kwargs(
    benchmark_id: str,
    *,
    format_: str | Unset = "json",
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    models: list[str] | None | Unset = UNSET,
    metrics: list[str] | None | Unset = UNSET,
    view: str | Unset = "full",
    statistics: str | Unset = "all",
    task: None | str | Unset = UNSET,
    subset: None | str | Unset = UNSET,
    target: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(tamarind_version, Unset):
        headers["Tamarind-Version"] = tamarind_version

    params: dict[str, Any] = {}

    params["format"] = format_

    json_cursor: None | str | Unset
    if isinstance(cursor, Unset):
        json_cursor = UNSET
    else:
        json_cursor = cursor
    params["cursor"] = json_cursor

    params["limit"] = limit

    json_models: list[str] | None | Unset
    if isinstance(models, Unset):
        json_models = UNSET
    elif isinstance(models, list):
        json_models = models

    else:
        json_models = models
    params["models"] = json_models

    json_metrics: list[str] | None | Unset
    if isinstance(metrics, Unset):
        json_metrics = UNSET
    elif isinstance(metrics, list):
        json_metrics = metrics

    else:
        json_metrics = metrics
    params["metrics"] = json_metrics

    params["view"] = view

    params["statistics"] = statistics

    json_task: None | str | Unset
    if isinstance(task, Unset):
        json_task = UNSET
    else:
        json_task = task
    params["task"] = json_task

    json_subset: None | str | Unset
    if isinstance(subset, Unset):
        json_subset = UNSET
    else:
        json_subset = subset
    params["subset"] = json_subset

    json_target: None | str | Unset
    if isinstance(target, Unset):
        json_target = UNSET
    else:
        json_target = target
    params["target"] = json_target

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/benchmarks/{benchmark_id}/results".format(
            benchmark_id=quote(str(benchmark_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | BenchmarkResults | Problem:
    if response.status_code == 200:
        response_200 = BenchmarkResults.from_dict(response.json())

        return response_200

    if response.status_code == 303:
        response_303 = cast(Any, None)
        return response_303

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
) -> Response[Any | BenchmarkResults | Problem]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    format_: str | Unset = "json",
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    models: list[str] | None | Unset = UNSET,
    metrics: list[str] | None | Unset = UNSET,
    view: str | Unset = "full",
    statistics: str | Unset = "all",
    task: None | str | Unset = UNSET,
    subset: None | str | Unset = UNSET,
    target: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Any | BenchmarkResults | Problem]:
    """Benchmark Results

     One page of a benchmark's results. `format=json` (the default) answers `resultSchema`, `statistics`,
    `subtasks` (when it has any), `items` and `nextCursor`, at most 4 MB a page: a row split across
    pages carries `designsContinued: true`. `nextCursor` is opaque: send it back as `cursor` unchanged;
    one that was changed, made up or taken from another list is 400 `invalid_cursor`. `format=csv`
    answers the whole table as `text/csv`, gzipped when the client accepts it. Over 4 MB gzipped it is a
    303 to a short-lived signed URL, only for a key sent as `Authorization: Bearer`: with `x-api-key` it
    is 422 `redirect_needs_bearer`, because clients forward that header to the redirect target. Fetch
    the URL without your key. `format` is a query parameter, not `Accept`. `task`, `subset` and `target`
    apply to hosted boards only: on your own benchmark they are 400 `invalid_filter`. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        format_ (str | Unset):  Default: 'json'.
        cursor (None | str | Unset):
        limit (int | Unset):  Default: 100.
        models (list[str] | None | Unset):
        metrics (list[str] | None | Unset):
        view (str | Unset):  Default: 'full'.
        statistics (str | Unset):  Default: 'all'.
        task (None | str | Unset):
        subset (None | str | Unset):
        target (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | BenchmarkResults | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
        format_=format_,
        cursor=cursor,
        limit=limit,
        models=models,
        metrics=metrics,
        view=view,
        statistics=statistics,
        task=task,
        subset=subset,
        target=target,
        tamarind_version=tamarind_version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    format_: str | Unset = "json",
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    models: list[str] | None | Unset = UNSET,
    metrics: list[str] | None | Unset = UNSET,
    view: str | Unset = "full",
    statistics: str | Unset = "all",
    task: None | str | Unset = UNSET,
    subset: None | str | Unset = UNSET,
    target: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Any | BenchmarkResults | Problem | None:
    """Benchmark Results

     One page of a benchmark's results. `format=json` (the default) answers `resultSchema`, `statistics`,
    `subtasks` (when it has any), `items` and `nextCursor`, at most 4 MB a page: a row split across
    pages carries `designsContinued: true`. `nextCursor` is opaque: send it back as `cursor` unchanged;
    one that was changed, made up or taken from another list is 400 `invalid_cursor`. `format=csv`
    answers the whole table as `text/csv`, gzipped when the client accepts it. Over 4 MB gzipped it is a
    303 to a short-lived signed URL, only for a key sent as `Authorization: Bearer`: with `x-api-key` it
    is 422 `redirect_needs_bearer`, because clients forward that header to the redirect target. Fetch
    the URL without your key. `format` is a query parameter, not `Accept`. `task`, `subset` and `target`
    apply to hosted boards only: on your own benchmark they are 400 `invalid_filter`. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        format_ (str | Unset):  Default: 'json'.
        cursor (None | str | Unset):
        limit (int | Unset):  Default: 100.
        models (list[str] | None | Unset):
        metrics (list[str] | None | Unset):
        view (str | Unset):  Default: 'full'.
        statistics (str | Unset):  Default: 'all'.
        task (None | str | Unset):
        subset (None | str | Unset):
        target (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | BenchmarkResults | Problem
    """

    return sync_detailed(
        benchmark_id=benchmark_id,
        client=client,
        format_=format_,
        cursor=cursor,
        limit=limit,
        models=models,
        metrics=metrics,
        view=view,
        statistics=statistics,
        task=task,
        subset=subset,
        target=target,
        tamarind_version=tamarind_version,
    ).parsed


async def asyncio_detailed(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    format_: str | Unset = "json",
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    models: list[str] | None | Unset = UNSET,
    metrics: list[str] | None | Unset = UNSET,
    view: str | Unset = "full",
    statistics: str | Unset = "all",
    task: None | str | Unset = UNSET,
    subset: None | str | Unset = UNSET,
    target: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Response[Any | BenchmarkResults | Problem]:
    """Benchmark Results

     One page of a benchmark's results. `format=json` (the default) answers `resultSchema`, `statistics`,
    `subtasks` (when it has any), `items` and `nextCursor`, at most 4 MB a page: a row split across
    pages carries `designsContinued: true`. `nextCursor` is opaque: send it back as `cursor` unchanged;
    one that was changed, made up or taken from another list is 400 `invalid_cursor`. `format=csv`
    answers the whole table as `text/csv`, gzipped when the client accepts it. Over 4 MB gzipped it is a
    303 to a short-lived signed URL, only for a key sent as `Authorization: Bearer`: with `x-api-key` it
    is 422 `redirect_needs_bearer`, because clients forward that header to the redirect target. Fetch
    the URL without your key. `format` is a query parameter, not `Accept`. `task`, `subset` and `target`
    apply to hosted boards only: on your own benchmark they are 400 `invalid_filter`. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        format_ (str | Unset):  Default: 'json'.
        cursor (None | str | Unset):
        limit (int | Unset):  Default: 100.
        models (list[str] | None | Unset):
        metrics (list[str] | None | Unset):
        view (str | Unset):  Default: 'full'.
        statistics (str | Unset):  Default: 'all'.
        task (None | str | Unset):
        subset (None | str | Unset):
        target (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | BenchmarkResults | Problem]
    """

    kwargs = _get_kwargs(
        benchmark_id=benchmark_id,
        format_=format_,
        cursor=cursor,
        limit=limit,
        models=models,
        metrics=metrics,
        view=view,
        statistics=statistics,
        task=task,
        subset=subset,
        target=target,
        tamarind_version=tamarind_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    benchmark_id: str,
    *,
    client: AuthenticatedClient | Client,
    format_: str | Unset = "json",
    cursor: None | str | Unset = UNSET,
    limit: int | Unset = 100,
    models: list[str] | None | Unset = UNSET,
    metrics: list[str] | None | Unset = UNSET,
    view: str | Unset = "full",
    statistics: str | Unset = "all",
    task: None | str | Unset = UNSET,
    subset: None | str | Unset = UNSET,
    target: None | str | Unset = UNSET,
    tamarind_version: str | Unset = UNSET,
) -> Any | BenchmarkResults | Problem | None:
    """Benchmark Results

     One page of a benchmark's results. `format=json` (the default) answers `resultSchema`, `statistics`,
    `subtasks` (when it has any), `items` and `nextCursor`, at most 4 MB a page: a row split across
    pages carries `designsContinued: true`. `nextCursor` is opaque: send it back as `cursor` unchanged;
    one that was changed, made up or taken from another list is 400 `invalid_cursor`. `format=csv`
    answers the whole table as `text/csv`, gzipped when the client accepts it. Over 4 MB gzipped it is a
    303 to a short-lived signed URL, only for a key sent as `Authorization: Bearer`: with `x-api-key` it
    is 422 `redirect_needs_bearer`, because clients forward that header to the redirect target. Fetch
    the URL without your key. `format` is a query parameter, not `Accept`. `task`, `subset` and `target`
    apply to hosted boards only: on your own benchmark they are 400 `invalid_filter`. Behind the
    `benchmarks-new` flag (off: 404 `not_found`); a caller in no organization is 403
    `organization_required`.

    Args:
        benchmark_id (str):
        format_ (str | Unset):  Default: 'json'.
        cursor (None | str | Unset):
        limit (int | Unset):  Default: 100.
        models (list[str] | None | Unset):
        metrics (list[str] | None | Unset):
        view (str | Unset):  Default: 'full'.
        statistics (str | Unset):  Default: 'all'.
        task (None | str | Unset):
        subset (None | str | Unset):
        target (None | str | Unset):
        tamarind_version (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | BenchmarkResults | Problem
    """

    return (
        await asyncio_detailed(
            benchmark_id=benchmark_id,
            client=client,
            format_=format_,
            cursor=cursor,
            limit=limit,
            models=models,
            metrics=metrics,
            view=view,
            statistics=statistics,
            task=task,
            subset=subset,
            target=target,
            tamarind_version=tamarind_version,
        )
    ).parsed
