from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="AgentDetailCustomSkillUpdatesItem")


@_attrs_define
class AgentDetailCustomSkillUpdatesItem:
    """
    Attributes:
        id (str): The custom skill's id.
        latest (int): The skill's newest version.
        name (str): The skill's name.
        pinned (int): The version this agent version uses.
    """

    id: str
    latest: int
    name: str
    pinned: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        latest = self.latest

        name = self.name

        pinned = self.pinned

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "latest": latest,
                "name": name,
                "pinned": pinned,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        latest = d.pop("latest")

        name = d.pop("name")

        pinned = d.pop("pinned")

        agent_detail_custom_skill_updates_item = cls(
            id=id,
            latest=latest,
            name=name,
            pinned=pinned,
        )

        agent_detail_custom_skill_updates_item.additional_properties = d
        return agent_detail_custom_skill_updates_item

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
