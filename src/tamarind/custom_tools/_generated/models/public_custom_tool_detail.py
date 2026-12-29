from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.public_custom_tool_detail_gputype import PublicCustomToolDetailGputype
from ..models.public_custom_tool_detail_memory import PublicCustomToolDetailMemory
from ..models.public_custom_tool_status import PublicCustomToolStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.public_custom_tool_github import PublicCustomToolGithub
    from ..models.public_version_detail import PublicVersionDetail


T = TypeVar("T", bound="PublicCustomToolDetail")


@_attrs_define
class PublicCustomToolDetail:
    """
    Attributes:
        auto_publish (bool):
        can_build (bool):
        can_edit (bool):
        cpu (int):
        created_at (str):
        default_version (None | str): The version used by default, such as `v3`. Null when no version is published.
        description (str):
        disk_gi (int): Total disk in GiB reserved for each run. 0 means Auto.
        display_name (str):
        est_time (str):
        etag (str): Opaque SDK-managed validator for this Tool snapshot.
        functions (list[str]):
        github (PublicCustomToolGithub):
        gpu_count (int): Number of GPUs of `gpuType` allocated to each run.
        gpu_type (PublicCustomToolDetailGputype):
        has_source (bool):
        home_disk_gi (int):
        max_runtime_seconds (int | None): Maximum runtime for a tool run, in seconds. Null means no tool-specific limit.
        memory (PublicCustomToolDetailMemory):
        name (str):
        paper_url (str):
        project_id (None | str): The project the tool is filed in. Null when it is in none.
        published (bool):
        serves_models (bool): True when that version also declares a `predictor`, so `POST /submit-job` of this tool
            with a trained model's `modelId` runs the model under the predictor's inputs (`GET
            /tools/{name}/schema?modelId=`). Always false while the custom-finetuning rollout is off.
        source_digest (None | str): SHA-256 digest of the current source archive after it has been admitted for a build.
            Null when the current source is unbuilt, absent, or hidden.
        status (PublicCustomToolStatus):
        tags (list[str]):
        trainable (bool): True when the published version's config.json has a `finetune` block, so `POST /submit-job` of
            this tool (settings = its hyperparameters, no `modelId`) trains a model that `GET /finetuned-models` then lists
            under this tool's name. Always false while your organization's custom-finetuning rollout is off.
        updated_at (str):
        version (None | PublicVersionDetail): The requested version, or the latest version when no version was
            requested.
        listed (bool | Unset): False when the published version's config.json sets `listed: false`: the tool is a
            pipeline stage only, left out of the tool catalog, search and `GET /tools`, and run by its training pipeline.
            Your organization still manages, builds and runs it here. Default: True.
        published_version (None | str | Unset): The published version, such as `v3`: `defaultVersion` while `published`
            is true, else null. `publishCustomTool` answers the version it published here.
    """

    auto_publish: bool
    can_build: bool
    can_edit: bool
    cpu: int
    created_at: str
    default_version: None | str
    description: str
    disk_gi: int
    display_name: str
    est_time: str
    etag: str
    functions: list[str]
    github: PublicCustomToolGithub
    gpu_count: int
    gpu_type: PublicCustomToolDetailGputype
    has_source: bool
    home_disk_gi: int
    max_runtime_seconds: int | None
    memory: PublicCustomToolDetailMemory
    name: str
    paper_url: str
    project_id: None | str
    published: bool
    serves_models: bool
    source_digest: None | str
    status: PublicCustomToolStatus
    tags: list[str]
    trainable: bool
    updated_at: str
    version: None | PublicVersionDetail
    listed: bool | Unset = True
    published_version: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.public_version_detail import PublicVersionDetail

        auto_publish = self.auto_publish

        can_build = self.can_build

        can_edit = self.can_edit

        cpu = self.cpu

        created_at = self.created_at

        default_version: None | str
        default_version = self.default_version

        description = self.description

        disk_gi = self.disk_gi

        display_name = self.display_name

        est_time = self.est_time

        etag = self.etag

        functions = self.functions

        github = self.github.to_dict()

        gpu_count = self.gpu_count

        gpu_type = self.gpu_type.value

        has_source = self.has_source

        home_disk_gi = self.home_disk_gi

        max_runtime_seconds: int | None
        max_runtime_seconds = self.max_runtime_seconds

        memory = self.memory.value

        name = self.name

        paper_url = self.paper_url

        project_id: None | str
        project_id = self.project_id

        published = self.published

        serves_models = self.serves_models

        source_digest: None | str
        source_digest = self.source_digest

        status = self.status.value

        tags = self.tags

        trainable = self.trainable

        updated_at = self.updated_at

        version: dict[str, Any] | None
        if isinstance(self.version, PublicVersionDetail):
            version = self.version.to_dict()
        else:
            version = self.version

        listed = self.listed

        published_version: None | str | Unset
        if isinstance(self.published_version, Unset):
            published_version = UNSET
        else:
            published_version = self.published_version

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "autoPublish": auto_publish,
                "canBuild": can_build,
                "canEdit": can_edit,
                "cpu": cpu,
                "createdAt": created_at,
                "defaultVersion": default_version,
                "description": description,
                "diskGi": disk_gi,
                "displayName": display_name,
                "estTime": est_time,
                "etag": etag,
                "functions": functions,
                "github": github,
                "gpuCount": gpu_count,
                "gpuType": gpu_type,
                "hasSource": has_source,
                "homeDiskGi": home_disk_gi,
                "maxRuntimeSeconds": max_runtime_seconds,
                "memory": memory,
                "name": name,
                "paperUrl": paper_url,
                "projectId": project_id,
                "published": published,
                "servesModels": serves_models,
                "sourceDigest": source_digest,
                "status": status,
                "tags": tags,
                "trainable": trainable,
                "updatedAt": updated_at,
                "version": version,
            }
        )
        if listed is not UNSET:
            field_dict["listed"] = listed
        if published_version is not UNSET:
            field_dict["publishedVersion"] = published_version

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.public_custom_tool_github import PublicCustomToolGithub
        from ..models.public_version_detail import PublicVersionDetail

        d = dict(src_dict)
        auto_publish = d.pop("autoPublish")

        can_build = d.pop("canBuild")

        can_edit = d.pop("canEdit")

        cpu = d.pop("cpu")

        created_at = d.pop("createdAt")

        def _parse_default_version(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        default_version = _parse_default_version(d.pop("defaultVersion"))

        description = d.pop("description")

        disk_gi = d.pop("diskGi")

        display_name = d.pop("displayName")

        est_time = d.pop("estTime")

        etag = d.pop("etag")

        functions = cast(list[str], d.pop("functions"))

        github = PublicCustomToolGithub.from_dict(d.pop("github"))

        gpu_count = d.pop("gpuCount")

        gpu_type = PublicCustomToolDetailGputype(d.pop("gpuType"))

        has_source = d.pop("hasSource")

        home_disk_gi = d.pop("homeDiskGi")

        def _parse_max_runtime_seconds(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        max_runtime_seconds = _parse_max_runtime_seconds(d.pop("maxRuntimeSeconds"))

        memory = PublicCustomToolDetailMemory(d.pop("memory"))

        name = d.pop("name")

        paper_url = d.pop("paperUrl")

        def _parse_project_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        project_id = _parse_project_id(d.pop("projectId"))

        published = d.pop("published")

        serves_models = d.pop("servesModels")

        def _parse_source_digest(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        source_digest = _parse_source_digest(d.pop("sourceDigest"))

        status = PublicCustomToolStatus(d.pop("status"))

        tags = cast(list[str], d.pop("tags"))

        trainable = d.pop("trainable")

        updated_at = d.pop("updatedAt")

        def _parse_version(data: object) -> None | PublicVersionDetail:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                version_type_0 = PublicVersionDetail.from_dict(data)

                return version_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PublicVersionDetail, data)

        version = _parse_version(d.pop("version"))

        listed = d.pop("listed", UNSET)

        def _parse_published_version(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        published_version = _parse_published_version(d.pop("publishedVersion", UNSET))

        public_custom_tool_detail = cls(
            auto_publish=auto_publish,
            can_build=can_build,
            can_edit=can_edit,
            cpu=cpu,
            created_at=created_at,
            default_version=default_version,
            description=description,
            disk_gi=disk_gi,
            display_name=display_name,
            est_time=est_time,
            etag=etag,
            functions=functions,
            github=github,
            gpu_count=gpu_count,
            gpu_type=gpu_type,
            has_source=has_source,
            home_disk_gi=home_disk_gi,
            max_runtime_seconds=max_runtime_seconds,
            memory=memory,
            name=name,
            paper_url=paper_url,
            project_id=project_id,
            published=published,
            serves_models=serves_models,
            source_digest=source_digest,
            status=status,
            tags=tags,
            trainable=trainable,
            updated_at=updated_at,
            version=version,
            listed=listed,
            published_version=published_version,
        )

        return public_custom_tool_detail
