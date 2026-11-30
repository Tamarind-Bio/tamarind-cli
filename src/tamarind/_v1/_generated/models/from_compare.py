from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.compare import Compare


T = TypeVar("T", bound="FromCompare")


@_attrs_define
class FromCompare:
    """
    Attributes:
        compare (Compare):
    """

    compare: Compare

    def to_dict(self) -> dict[str, Any]:
        compare = self.compare.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "compare": compare,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.compare import Compare

        d = dict(src_dict)
        compare = Compare.from_dict(d.pop("compare"))

        from_compare = cls(
            compare=compare,
        )

        return from_compare
