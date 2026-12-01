from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.all_of_gate import AllOfGate


T = TypeVar("T", bound="FromAllOf")


@_attrs_define
class FromAllOf:
    """
    Attributes:
        all_of (list[AllOfGate]):
    """

    all_of: list[AllOfGate]

    def to_dict(self) -> dict[str, Any]:
        all_of = []
        for all_of_item_data in self.all_of:
            all_of_item = all_of_item_data.to_dict()
            all_of.append(all_of_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "allOf": all_of,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.all_of_gate import AllOfGate

        d = dict(src_dict)
        all_of = []
        _all_of = d.pop("allOf")
        for all_of_item_data in _all_of:
            all_of_item = AllOfGate.from_dict(all_of_item_data)

            all_of.append(all_of_item)

        from_all_of = cls(
            all_of=all_of,
        )

        return from_all_of
