from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="DesignPropertyRef")


@_attrs_define
class DesignPropertyRef:
    """
    Attributes:
        design_property (str):
    """

    design_property: str

    def to_dict(self) -> dict[str, Any]:
        design_property = self.design_property

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "designProperty": design_property,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        design_property = d.pop("designProperty")

        design_property_ref = cls(
            design_property=design_property,
        )

        return design_property_ref
