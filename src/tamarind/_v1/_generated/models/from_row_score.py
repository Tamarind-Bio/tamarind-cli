from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="FromRowScore")


@_attrs_define
class FromRowScore:
    """
    Attributes:
        row_score (str):
    """

    row_score: str

    def to_dict(self) -> dict[str, Any]:
        row_score = self.row_score

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "rowScore": row_score,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        row_score = d.pop("rowScore")

        from_row_score = cls(
            row_score=row_score,
        )

        return from_row_score
