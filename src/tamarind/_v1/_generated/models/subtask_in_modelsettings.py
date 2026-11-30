from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.subtask_in_modelsettings_additional_property import (
        SubtaskInModelsettingsAdditionalProperty,
    )


T = TypeVar("T", bound="SubtaskInModelsettings")


@_attrs_define
class SubtaskInModelsettings:
    """ """

    additional_properties: dict[str, SubtaskInModelsettingsAdditionalProperty] = _attrs_field(
        init=False, factory=dict
    )

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            field_dict[prop_name] = prop.to_dict()

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.subtask_in_modelsettings_additional_property import (
            SubtaskInModelsettingsAdditionalProperty,
        )

        d = dict(src_dict)
        subtask_in_modelsettings = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():
            additional_property = SubtaskInModelsettingsAdditionalProperty.from_dict(prop_dict)

            additional_properties[prop_name] = additional_property

        subtask_in_modelsettings.additional_properties = additional_properties
        return subtask_in_modelsettings

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> SubtaskInModelsettingsAdditionalProperty:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: SubtaskInModelsettingsAdditionalProperty) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
