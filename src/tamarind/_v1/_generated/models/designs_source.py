from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="DesignsSource")


@_attrs_define
class DesignsSource:
    """Imported designs for a `dataset` pseudo-model: molecules of another group, attached to rows by a property.

    Attributes:
        group (str):
        row_by (str):
    """

    group: str
    row_by: str

    def to_dict(self) -> dict[str, Any]:
        group = self.group

        row_by = self.row_by

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "group": group,
                "rowBy": row_by,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        group = d.pop("group")

        row_by = d.pop("rowBy")

        designs_source = cls(
            group=group,
            row_by=row_by,
        )

        return designs_source
