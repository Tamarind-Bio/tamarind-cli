from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="PublicCustomToolProject")


@_attrs_define
class PublicCustomToolProject:
    """
    Attributes:
        project_id (None | str): The project the tool is filed in now. Null when it is in none.
    """

    project_id: None | str

    def to_dict(self) -> dict[str, Any]:
        project_id: None | str
        project_id = self.project_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "projectId": project_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_project_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        project_id = _parse_project_id(d.pop("projectId"))

        public_custom_tool_project = cls(
            project_id=project_id,
        )

        return public_custom_tool_project
