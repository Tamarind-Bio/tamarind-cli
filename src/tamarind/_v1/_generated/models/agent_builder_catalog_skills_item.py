from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.agent_builder_catalog_skills_item_kind import AgentBuilderCatalogSkillsItemKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="AgentBuilderCatalogSkillsItem")


@_attrs_define
class AgentBuilderCatalogSkillsItem:
    """
    Attributes:
        description (str | Unset):
        kind (AgentBuilderCatalogSkillsItemKind | Unset):
        name (str | Unset):
    """

    description: str | Unset = UNSET
    kind: AgentBuilderCatalogSkillsItemKind | Unset = UNSET
    name: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        description = self.description

        kind: str | Unset = UNSET
        if not isinstance(self.kind, Unset):
            kind = self.kind.value

        name = self.name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if description is not UNSET:
            field_dict["description"] = description
        if kind is not UNSET:
            field_dict["kind"] = kind
        if name is not UNSET:
            field_dict["name"] = name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        description = d.pop("description", UNSET)

        _kind = d.pop("kind", UNSET)
        kind: AgentBuilderCatalogSkillsItemKind | Unset
        if isinstance(_kind, Unset):
            kind = UNSET
        else:
            kind = AgentBuilderCatalogSkillsItemKind(_kind)

        name = d.pop("name", UNSET)

        agent_builder_catalog_skills_item = cls(
            description=description,
            kind=kind,
            name=name,
        )

        agent_builder_catalog_skills_item.additional_properties = d
        return agent_builder_catalog_skills_item

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
