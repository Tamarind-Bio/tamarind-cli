from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="FromDesignProperty")


@_attrs_define
class FromDesignProperty:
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

        from_design_property = cls(
            design_property=design_property,
        )

        return from_design_property
