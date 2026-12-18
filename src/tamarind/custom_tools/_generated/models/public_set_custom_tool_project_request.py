from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="PublicSetCustomToolProjectRequest")


@_attrs_define
class PublicSetCustomToolProjectRequest:
    """
    Attributes:
        project_id (None | str | Unset): The project to file the tool in (a project id or name). Pass null to take the
            tool out of its project.
    """

    project_id: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        project_id: None | str | Unset
        if isinstance(self.project_id, Unset):
            project_id = UNSET
        else:
            project_id = self.project_id

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if project_id is not UNSET:
            field_dict["projectId"] = project_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_project_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        project_id = _parse_project_id(d.pop("projectId", UNSET))

        public_set_custom_tool_project_request = cls(
            project_id=project_id,
        )

        return public_set_custom_tool_project_request
