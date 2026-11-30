from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="RowsByGroup")


@_attrs_define
class RowsByGroup:
    """The benchmark's rows that are also members of another MolDB group.

    Attributes:
        group_id (str):
    """

    group_id: str

    def to_dict(self) -> dict[str, Any]:
        group_id = self.group_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "groupId": group_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        group_id = d.pop("groupId")

        rows_by_group = cls(
            group_id=group_id,
        )

        return rows_by_group
