from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.public_create_custom_tool_request_gpucount import (
    PublicCreateCustomToolRequestGpucount,
)
from ..models.public_create_custom_tool_request_gputype import PublicCreateCustomToolRequestGputype
from ..models.public_create_custom_tool_request_memory import PublicCreateCustomToolRequestMemory
from ..types import UNSET, Unset

T = TypeVar("T", bound="PublicCreateCustomToolRequest")


@_attrs_define
class PublicCreateCustomToolRequest:
    """
    Attributes:
        name (str): A unique lowercase name containing letters, numbers, and hyphens.
        cpu (int | Unset): Number of CPU cores allocated to each run. Defaults to 1. At most 8, except 56 when gpuType
            is "None" or L4, and more with several GPUs (gpuCount 4 or 8): 44 for 4 x L40S, up to 128. Runs above 8 cores or
            180Gi are billed by the machine they need; runs on several GPUs are billed their whole machine. Default: 1.
        description (str | Unset): Short explanation of the tool. Defaults to an empty string. Default: ''.
        display_name (str | Unset): Human-readable name shown in the UI. Defaults to an empty string. Default: ''.
        gpu_count (PublicCreateCustomToolRequestGpucount | Unset): Number of GPUs of `gpuType` allocated to each run.
            Defaults to 1. More than 1 requires gpuType L40S, A100, H100, H200, or B200. Default:
            PublicCreateCustomToolRequestGpucount.VALUE_1.
        gpu_type (PublicCreateCustomToolRequestGputype | Unset): GPU allocated to each run: "None", T4, L4, L40S, A100,
            H100, H200, B200, or RTX-PRO-6000. Defaults to "None". A10 is retired: it is still accepted and runs on L4.
            Default: PublicCreateCustomToolRequestGputype.NONE.
        memory (PublicCreateCustomToolRequestMemory | Unset): Memory allocated to each run. Defaults to "8Gi". At most
            "180Gi", except "448Gi" when gpuType is "None", "192Gi" when gpuType is L4, and more with several GPUs (gpuCount
            4 or 8): "340Gi" for 4 x L40S, up to "1024Gi". Default: PublicCreateCustomToolRequestMemory.VALUE_0.
        project_id (None | str | Unset): The project to file the new tool in (a project id or name). Required when your
            organization requires every custom tool to be in a project.
    """

    name: str
    cpu: int | Unset = 1
    description: str | Unset = ""
    display_name: str | Unset = ""
    gpu_count: PublicCreateCustomToolRequestGpucount | Unset = (
        PublicCreateCustomToolRequestGpucount.VALUE_1
    )
    gpu_type: PublicCreateCustomToolRequestGputype | Unset = (
        PublicCreateCustomToolRequestGputype.NONE
    )
    memory: PublicCreateCustomToolRequestMemory | Unset = (
        PublicCreateCustomToolRequestMemory.VALUE_0
    )
    project_id: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        cpu = self.cpu

        description = self.description

        display_name = self.display_name

        gpu_count: int | Unset = UNSET
        if not isinstance(self.gpu_count, Unset):
            gpu_count = self.gpu_count.value

        gpu_type: str | Unset = UNSET
        if not isinstance(self.gpu_type, Unset):
            gpu_type = self.gpu_type.value

        memory: str | Unset = UNSET
        if not isinstance(self.memory, Unset):
            memory = self.memory.value

        project_id: None | str | Unset
        if isinstance(self.project_id, Unset):
            project_id = UNSET
        else:
            project_id = self.project_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "name": name,
            }
        )
        if cpu is not UNSET:
            field_dict["cpu"] = cpu
        if description is not UNSET:
            field_dict["description"] = description
        if display_name is not UNSET:
            field_dict["displayName"] = display_name
        if gpu_count is not UNSET:
            field_dict["gpuCount"] = gpu_count
        if gpu_type is not UNSET:
            field_dict["gpuType"] = gpu_type
        if memory is not UNSET:
            field_dict["memory"] = memory
        if project_id is not UNSET:
            field_dict["projectId"] = project_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        cpu = d.pop("cpu", UNSET)

        description = d.pop("description", UNSET)

        display_name = d.pop("displayName", UNSET)

        _gpu_count = d.pop("gpuCount", UNSET)
        gpu_count: PublicCreateCustomToolRequestGpucount | Unset
        if isinstance(_gpu_count, Unset):
            gpu_count = UNSET
        else:
            gpu_count = PublicCreateCustomToolRequestGpucount(_gpu_count)

        _gpu_type = d.pop("gpuType", UNSET)
        gpu_type: PublicCreateCustomToolRequestGputype | Unset
        if isinstance(_gpu_type, Unset):
            gpu_type = UNSET
        else:
            gpu_type = PublicCreateCustomToolRequestGputype(_gpu_type)

        _memory = d.pop("memory", UNSET)
        memory: PublicCreateCustomToolRequestMemory | Unset
        if isinstance(_memory, Unset):
            memory = UNSET
        else:
            memory = PublicCreateCustomToolRequestMemory(_memory)

        def _parse_project_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        project_id = _parse_project_id(d.pop("projectId", UNSET))

        public_create_custom_tool_request = cls(
            name=name,
            cpu=cpu,
            description=description,
            display_name=display_name,
            gpu_count=gpu_count,
            gpu_type=gpu_type,
            memory=memory,
            project_id=project_id,
        )

        return public_create_custom_tool_request
