"""Handwritten facade adapter over the pinned openapi-python-client output."""

from __future__ import annotations

from typing import Any, NamedTuple, TypeAlias, cast

from tamarind import attribution
from tamarind.custom_tools._generated.client import Client as GeneratedClient
from tamarind.custom_tools._generated.types import UNSET
from tamarind.custom_tools._generated.models.public_create_custom_tool_request import (
    PublicCreateCustomToolRequest as CreateModel,
)
from tamarind.custom_tools._generated.models.public_create_version_request import (
    PublicCreateVersionRequest as CreateVersionModel,
)
from tamarind.custom_tools._generated.models.public_custom_tool_gputype import (
    PublicCustomToolGputype as GeneratedGpuType,
)
from tamarind.custom_tools._generated.models.public_custom_tool_memory import (
    PublicCustomToolMemory as GeneratedMemorySize,
)
from tamarind.custom_tools._generated.models.public_custom_tool_status import (
    PublicCustomToolStatus as GeneratedToolStatus,
)
from tamarind.custom_tools._generated.models.public_set_secret_env_value_request import (
    PublicSetSecretEnvValueRequest as SetSecretEnvValueModel,
)
from tamarind.custom_tools._generated.models.public_set_secret_env_values_request import (
    PublicSetSecretEnvValuesRequest as SetSecretEnvValuesModel,
)
from tamarind.custom_tools._generated.models.public_update_custom_tool_request import (
    PublicUpdateCustomToolRequest as UpdateModel,
)
from tamarind.custom_tools._generated.models.public_version import PublicVersion as VersionModel
from tamarind.custom_tools._generated.models.public_version_status import (
    PublicVersionStatus as GeneratedVersionStatus,
)
from tamarind.errors import TamarindError
from tamarind.http import HTTPClient

from ._generated.api.custom_tools import (
    build_custom_tool,
    cancel_custom_tool_build,
    clear_custom_tool_secret_env_value,
    create_custom_tool,
    create_custom_tool_upload,
    delete_custom_tool,
    get_custom_tool,
    list_custom_tool_build_logs,
    list_custom_tool_secret_env,
    list_custom_tool_versions,
    list_custom_tools,
    publish_custom_tool,
    set_custom_tool_secret_env_value,
    set_custom_tool_secret_env_values,
    update_custom_tool,
    validate_custom_tool_config,
)

GpuType: TypeAlias = GeneratedGpuType
MemorySize: TypeAlias = GeneratedMemorySize
PublicCustomToolStatus: TypeAlias = GeneratedToolStatus
PublicVersionStatus: TypeAlias = GeneratedVersionStatus
PublicCreateCustomToolRequest: TypeAlias = dict[str, Any]
PublicUpdateCustomToolRequest: TypeAlias = dict[str, Any]
PublicCreateVersionRequest: TypeAlias = dict[str, Any]
PublicCustomTool: TypeAlias = dict[str, Any]
PublicVersion: TypeAlias = dict[str, Any]
PublicBuildResult: TypeAlias = dict[str, Any]
PublicBuildLogPage: TypeAlias = dict[str, Any]


class _Operation(NamedTuple):
    endpoint: Any
    success_status: int


_LIST_CUSTOM_TOOLS = _Operation(list_custom_tools, 200)
_CREATE_CUSTOM_TOOL = _Operation(create_custom_tool, 201)
_GET_CUSTOM_TOOL = _Operation(get_custom_tool, 200)
_UPDATE_CUSTOM_TOOL = _Operation(update_custom_tool, 200)
_CREATE_CUSTOM_TOOL_UPLOAD = _Operation(create_custom_tool_upload, 201)
_LIST_CUSTOM_TOOL_VERSIONS = _Operation(list_custom_tool_versions, 200)
_BUILD_CUSTOM_TOOL_VERSION = _Operation(build_custom_tool, 202)
_CANCEL_CUSTOM_TOOL_BUILD = _Operation(cancel_custom_tool_build, 200)
_LIST_CUSTOM_TOOL_BUILD_LOGS = _Operation(list_custom_tool_build_logs, 200)
_PUBLISH_CUSTOM_TOOL_VERSION = _Operation(publish_custom_tool, 200)
_LIST_CUSTOM_TOOL_SECRET_ENV = _Operation(list_custom_tool_secret_env, 200)
_SET_CUSTOM_TOOL_SECRET_ENV_VALUES = _Operation(set_custom_tool_secret_env_values, 200)
_SET_CUSTOM_TOOL_SECRET_ENV_VALUE = _Operation(set_custom_tool_secret_env_value, 200)
_CLEAR_CUSTOM_TOOL_SECRET_ENV_VALUE = _Operation(clear_custom_tool_secret_env_value, 200)
# Declared so the generation test can pin its success status; the SDK does not call it yet.
_VALIDATE_CUSTOM_TOOL_CONFIG = _Operation(validate_custom_tool_config, 200)

_MODEL_OPERATIONS = (
    _LIST_CUSTOM_TOOLS,
    _CREATE_CUSTOM_TOOL,
    _GET_CUSTOM_TOOL,
    _UPDATE_CUSTOM_TOOL,
    _CREATE_CUSTOM_TOOL_UPLOAD,
    _LIST_CUSTOM_TOOL_VERSIONS,
    _BUILD_CUSTOM_TOOL_VERSION,
    _CANCEL_CUSTOM_TOOL_BUILD,
    _LIST_CUSTOM_TOOL_BUILD_LOGS,
    _PUBLISH_CUSTOM_TOOL_VERSION,
    _LIST_CUSTOM_TOOL_SECRET_ENV,
    _SET_CUSTOM_TOOL_SECRET_ENV_VALUES,
    _SET_CUSTOM_TOOL_SECRET_ENV_VALUE,
    _CLEAR_CUSTOM_TOOL_SECRET_ENV_VALUE,
    _VALIDATE_CUSTOM_TOOL_CONFIG,
)


class GeneratedCustomToolsTransport:
    """Expose the generated endpoint semantics through Tamarind's shared HTTP/error boundary."""

    def __init__(self, client: HTTPClient):
        self._client = client
        self._parser = GeneratedClient(base_url=client.base_url)

    def _sync(
        self, operation: _Operation, kwargs: dict[str, Any], timeout: float | None = None
    ) -> Any:
        response = self._client.request(timeout=timeout, **_http_kwargs(kwargs))
        return self._parse(operation, response)

    async def _async(
        self, operation: _Operation, kwargs: dict[str, Any], timeout: float | None = None
    ) -> Any:
        response = await self._client.request_async(timeout=timeout, **_http_kwargs(kwargs))
        return self._parse(operation, response)

    def _parse(self, operation: _Operation, response: Any) -> dict[str, Any]:
        if response.status_code != operation.success_status:
            raise TamarindError("Custom Tools response did not match the generated contract")
        try:
            parsed = operation.endpoint._parse_response(client=self._parser, response=response)
            wire = cast(dict[str, Any], parsed.to_dict())
            # The generator's nullable union can fall back to a raw dict.
            # Validate a selected version with its generated model before exposing it.
            if operation is _GET_CUSTOM_TOOL and wire.get("version") is not None:
                VersionModel.from_dict(wire["version"])
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise TamarindError(
                "Custom Tools response did not match the generated contract"
            ) from exc
        return wire

    def submit_test_job(
        self,
        *,
        name: str,
        version: str,
        lifetime_etag: str,
        job_name: str,
        settings: dict[str, Any],
    ) -> Any:
        """Submit through the website proxy to canonical Python jobs (including design splits).

        This jobs operation is outside the generated Custom Tools lifecycle contract.
        Keep the test marker here so every facade/CLI caller uses the same wire shape.
        """
        return self._client.post_json(
            "v2/jobs",
            json={
                "jobName": job_name,
                "type": name,
                "toolRef": version,
                "toolLifetimeEtag": lifetime_etag,
                "batch": f"test-{name}",
                "settings": settings,
                "jobSource": attribution.channel(),
            },
        )

    def list_custom_tools(
        self,
        status: PublicCustomToolStatus | None = None,
        published: bool | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._sync(
            _LIST_CUSTOM_TOOLS,
            list_custom_tools._get_kwargs(
                status=GeneratedToolStatus(status) if status is not None else None,
                published=published,
                limit=50 if limit is None else limit,
                cursor=cursor,
            ),
            timeout,
        )

    def create_custom_tool(
        self, body: PublicCreateCustomToolRequest, *, timeout: float | None = None
    ) -> PublicCustomTool:
        return self._sync(
            _CREATE_CUSTOM_TOOL,
            create_custom_tool._get_kwargs(body=CreateModel.from_dict(body)),
            timeout,
        )

    def delete_custom_tool(self, name: str, etag: str, *, timeout: float | None = None) -> None:
        response = self._client.request(
            timeout=timeout,
            **_http_kwargs(delete_custom_tool._get_kwargs(name=name, if_match=etag)),
        )
        if response.status_code != 204:
            raise TamarindError("Custom Tools response did not match the generated contract")

    def get_custom_tool(
        self, name: str, *, etag: str | None = None, timeout: float | None = None
    ) -> PublicCustomTool:
        return self._sync(
            _GET_CUSTOM_TOOL,
            get_custom_tool._get_kwargs(name=name, if_match=UNSET if etag is None else etag),
            timeout,
        )

    def update_custom_tool(
        self,
        name: str,
        etag: str,
        body: PublicUpdateCustomToolRequest,
        *,
        timeout: float | None = None,
    ) -> PublicCustomTool:
        return self._sync(
            _UPDATE_CUSTOM_TOOL,
            update_custom_tool._get_kwargs(
                name=name,
                body=UpdateModel.from_dict(body),
                if_match=etag,
            ),
            timeout,
        )

    # Secret variables are write-only: these send values and get back only the names that have one.
    def list_custom_tool_secret_env(self, name: str, *, timeout: float | None = None) -> list[str]:
        wire = self._sync(
            _LIST_CUSTOM_TOOL_SECRET_ENV,
            list_custom_tool_secret_env._get_kwargs(name=name),
            timeout,
        )
        return list(wire["names"])

    def set_custom_tool_secret_env_values(
        self, name: str, values: dict[str, str | None], *, timeout: float | None = None
    ) -> list[str]:
        wire = self._sync(
            _SET_CUSTOM_TOOL_SECRET_ENV_VALUES,
            set_custom_tool_secret_env_values._get_kwargs(
                name=name, body=SetSecretEnvValuesModel.from_dict({"values": values})
            ),
            timeout,
        )
        return list(wire["names"])

    def set_custom_tool_secret_env_value(
        self, name: str, variable: str, value: str, *, timeout: float | None = None
    ) -> list[str]:
        wire = self._sync(
            _SET_CUSTOM_TOOL_SECRET_ENV_VALUE,
            set_custom_tool_secret_env_value._get_kwargs(
                name=name,
                variable=variable,
                body=SetSecretEnvValueModel.from_dict({"value": value}),
            ),
            timeout,
        )
        return list(wire["names"])

    def clear_custom_tool_secret_env_value(
        self, name: str, variable: str, *, timeout: float | None = None
    ) -> list[str]:
        wire = self._sync(
            _CLEAR_CUSTOM_TOOL_SECRET_ENV_VALUE,
            clear_custom_tool_secret_env_value._get_kwargs(name=name, variable=variable),
            timeout,
        )
        return list(wire["names"])

    def create_custom_tool_upload(
        self, name: str, *, etag: str | None = None, timeout: float | None = None
    ) -> dict[str, Any]:
        return self._sync(
            _CREATE_CUSTOM_TOOL_UPLOAD,
            create_custom_tool_upload._get_kwargs(
                name=name, if_match=UNSET if etag is None else etag
            ),
            timeout,
        )

    def list_custom_tool_versions(
        self,
        name: str,
        status: PublicVersionStatus | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        *,
        etag: str | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._sync(
            _LIST_CUSTOM_TOOL_VERSIONS,
            list_custom_tool_versions._get_kwargs(
                name=name,
                if_match=UNSET if etag is None else etag,
                status=GeneratedVersionStatus(status) if status is not None else None,
                limit=50 if limit is None else limit,
                cursor=cursor,
            ),
            timeout,
        )

    def build_custom_tool_version(
        self,
        name: str,
        etag: str,
        body: PublicCreateVersionRequest,
        *,
        idempotency_key: str | None = None,
        timeout: float | None = None,
    ) -> PublicBuildResult:
        return self._sync(
            _BUILD_CUSTOM_TOOL_VERSION,
            build_custom_tool._get_kwargs(
                name=name,
                if_match=etag,
                idempotency_key=UNSET if idempotency_key is None else idempotency_key,
                body=CreateVersionModel.from_dict(body),
            ),
            timeout,
        )

    def get_custom_tool_version(
        self, name: str, version: str, *, etag: str | None = None, timeout: float | None = None
    ) -> PublicVersion:
        detail = self._sync(
            _GET_CUSTOM_TOOL,
            get_custom_tool._get_kwargs(
                name=name,
                version=version,
                if_match=UNSET if etag is None else etag,
            ),
            timeout,
        )
        return _selected_version(detail)

    def cancel_custom_tool_build(
        self, name: str, version: str, etag: str, *, timeout: float | None = None
    ) -> PublicVersion:
        return self._sync(
            _CANCEL_CUSTOM_TOOL_BUILD,
            cancel_custom_tool_build._get_kwargs(
                name=name,
                version=version,
                if_match=etag,
            ),
            timeout,
        )

    def list_custom_tool_build_logs(
        self,
        name: str,
        version: str,
        cursor: str | None = None,
        *,
        etag: str | None = None,
        timeout: float | None = None,
    ) -> PublicBuildLogPage:
        return self._sync(
            _LIST_CUSTOM_TOOL_BUILD_LOGS,
            list_custom_tool_build_logs._get_kwargs(
                name=name,
                if_match=UNSET if etag is None else etag,
                version=version,
                cursor=cursor,
            ),
            timeout,
        )

    def publish_custom_tool_version(
        self, name: str, version: str, etag: str, *, timeout: float | None = None
    ) -> PublicCustomTool:
        return self._sync(
            _PUBLISH_CUSTOM_TOOL_VERSION,
            publish_custom_tool._get_kwargs(
                name=name,
                version=version,
                if_match=etag,
            ),
            timeout,
        )

    async def get_custom_tool_version_async(
        self, name: str, version: str, *, etag: str | None = None, timeout: float | None = None
    ) -> PublicVersion:
        detail = await self._async(
            _GET_CUSTOM_TOOL,
            get_custom_tool._get_kwargs(
                name=name,
                version=version,
                if_match=UNSET if etag is None else etag,
            ),
            timeout,
        )
        return _selected_version(detail)

    async def list_custom_tool_build_logs_async(
        self,
        name: str,
        version: str,
        cursor: str | None = None,
        *,
        etag: str | None = None,
        timeout: float | None = None,
    ) -> PublicBuildLogPage:
        return await self._async(
            _LIST_CUSTOM_TOOL_BUILD_LOGS,
            list_custom_tool_build_logs._get_kwargs(
                name=name,
                if_match=UNSET if etag is None else etag,
                version=version,
                cursor=cursor,
            ),
            timeout,
        )


def _http_kwargs(kwargs: dict[str, Any]) -> dict[str, Any]:
    """Adapt generated requests to the current public-edge transport contract.

    Vercel evaluates an incoming ``If-Match`` against the mutation response after
    the backend has committed it, which replaces a successful response carrying
    the new ETag with an edge-generated 412. The backend accepts this private
    spelling for the forwarded precondition, while generated code and public SDK
    signatures remain synchronized to the standard OpenAPI field.
    """
    values = dict(kwargs)
    headers = values.get("headers")
    if isinstance(headers, dict) and "If-Match" in headers:
        forwarded_headers = dict(headers)
        forwarded_headers["X-Tamarind-If-Match"] = forwarded_headers.pop("If-Match")
        values["headers"] = forwarded_headers
    values["path"] = values.pop("url")
    return cast(dict[str, Any], values)


def _selected_version(detail: dict[str, Any]) -> PublicVersion:
    version = detail.get("version")
    if not isinstance(version, dict):
        raise TamarindError("Custom Tools response did not include the requested version")
    return version
