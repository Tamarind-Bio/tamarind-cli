from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.agent_detail_agent import AgentDetailAgent
    from ..models.agent_detail_custom_skill_updates_item import AgentDetailCustomSkillUpdatesItem
    from ..models.agent_detail_version import AgentDetailVersion


T = TypeVar("T", bound="AgentDetail")


@_attrs_define
class AgentDetail:
    """One agent and one of its versions, as the agent service stores it, in snake_case.

    Attributes:
        agent (AgentDetailAgent): The agent.
        custom_skill_updates (list[AgentDetailCustomSkillUpdatesItem]): Newer versions of custom skills this version
            uses; empty unless you can save the agent.
        version (AgentDetailVersion): The version read: the latest, or the one `version` names.
    """

    agent: AgentDetailAgent
    custom_skill_updates: list[AgentDetailCustomSkillUpdatesItem]
    version: AgentDetailVersion
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        agent = self.agent.to_dict()

        custom_skill_updates = []
        for custom_skill_updates_item_data in self.custom_skill_updates:
            custom_skill_updates_item = custom_skill_updates_item_data.to_dict()
            custom_skill_updates.append(custom_skill_updates_item)

        version = self.version.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "agent": agent,
                "custom_skill_updates": custom_skill_updates,
                "version": version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.agent_detail_agent import AgentDetailAgent
        from ..models.agent_detail_custom_skill_updates_item import (
            AgentDetailCustomSkillUpdatesItem,
        )
        from ..models.agent_detail_version import AgentDetailVersion

        d = dict(src_dict)
        agent = AgentDetailAgent.from_dict(d.pop("agent"))

        custom_skill_updates = []
        _custom_skill_updates = d.pop("custom_skill_updates")
        for custom_skill_updates_item_data in _custom_skill_updates:
            custom_skill_updates_item = AgentDetailCustomSkillUpdatesItem.from_dict(
                custom_skill_updates_item_data
            )

            custom_skill_updates.append(custom_skill_updates_item)

        version = AgentDetailVersion.from_dict(d.pop("version"))

        agent_detail = cls(
            agent=agent,
            custom_skill_updates=custom_skill_updates,
            version=version,
        )

        agent_detail.additional_properties = d
        return agent_detail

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
