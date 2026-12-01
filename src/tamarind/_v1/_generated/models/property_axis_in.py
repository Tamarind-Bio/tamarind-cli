from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="PropertyAxisIn")


@_attrs_define
class PropertyAxisIn:
    """A scatter axis read from the rows instead of a metric: a row property (a measured value such as log10 KD), the
    same on every model's point for a row.

        Attributes:
            property_ (str):
    """

    property_: str

    def to_dict(self) -> dict[str, Any]:
        property_ = self.property_

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "property": property_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        property_ = d.pop("property")

        property_axis_in = cls(
            property_=property_,
        )

        return property_axis_in
