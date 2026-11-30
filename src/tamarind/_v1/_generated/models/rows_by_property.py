from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="RowsByProperty")


@_attrs_define
class RowsByProperty:
    """The rows whose property `property` equals `equals` (one value or any of a list).

    Attributes:
        equals (bool | float | int | list[bool | float | int | str] | str):
        property_ (str):
    """

    equals: bool | float | int | list[bool | float | int | str] | str
    property_: str

    def to_dict(self) -> dict[str, Any]:
        equals: bool | float | int | list[bool | float | int | str] | str
        if isinstance(self.equals, list):
            equals = []
            for equals_type_4_item_data in self.equals:
                equals_type_4_item: bool | float | int | str
                equals_type_4_item = equals_type_4_item_data
                equals.append(equals_type_4_item)

        else:
            equals = self.equals

        property_ = self.property_

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "equals": equals,
                "property": property_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_equals(
            data: object,
        ) -> bool | float | int | list[bool | float | int | str] | str:
            try:
                if not isinstance(data, list):
                    raise TypeError()
                equals_type_4 = []
                _equals_type_4 = data
                for equals_type_4_item_data in _equals_type_4:

                    def _parse_equals_type_4_item(data: object) -> bool | float | int | str:
                        return cast(bool | float | int | str, data)

                    equals_type_4_item = _parse_equals_type_4_item(equals_type_4_item_data)

                    equals_type_4.append(equals_type_4_item)

                return equals_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(bool | float | int | list[bool | float | int | str] | str, data)

        equals = _parse_equals(d.pop("equals"))

        property_ = d.pop("property")

        rows_by_property = cls(
            equals=equals,
            property_=property_,
        )

        return rows_by_property
