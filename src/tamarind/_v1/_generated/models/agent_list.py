from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.agent_list_agents_item import AgentListAgentsItem
    from ..models.agent_list_org_agents_item import AgentListOrgAgentsItem


T = TypeVar("T", bound="AgentList")


@_attrs_define
class AgentList:
    """Your agents and your colleagues' published ones, as the agent service stores it, in snake_case.

    Attributes:
        agents (list[AgentListAgentsItem]): Your own agents, drafts and published, newest first.
        org (None | str): Your organization, or null outside one.
        org_agents (list[AgentListOrgAgentsItem]): Agents colleagues published to your organization, newest first.
        starting_agent (None | str): The agent your new chats start with, while you can still use it.
    """

    agents: list[AgentListAgentsItem]
    org: None | str
    org_agents: list[AgentListOrgAgentsItem]
    starting_agent: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        agents = []
        for agents_item_data in self.agents:
            agents_item = agents_item_data.to_dict()
            agents.append(agents_item)

        org: None | str
        org = self.org

        org_agents = []
        for org_agents_item_data in self.org_agents:
            org_agents_item = org_agents_item_data.to_dict()
            org_agents.append(org_agents_item)

        starting_agent: None | str
        starting_agent = self.starting_agent

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "agents": agents,
                "org": org,
                "org_agents": org_agents,
                "starting_agent": starting_agent,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.agent_list_agents_item import AgentListAgentsItem
        from ..models.agent_list_org_agents_item import AgentListOrgAgentsItem

        d = dict(src_dict)
        agents = []
        _agents = d.pop("agents")
        for agents_item_data in _agents:
            agents_item = AgentListAgentsItem.from_dict(agents_item_data)

            agents.append(agents_item)

        def _parse_org(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        org = _parse_org(d.pop("org"))

        org_agents = []
        _org_agents = d.pop("org_agents")
        for org_agents_item_data in _org_agents:
            org_agents_item = AgentListOrgAgentsItem.from_dict(org_agents_item_data)

            org_agents.append(org_agents_item)

        def _parse_starting_agent(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        starting_agent = _parse_starting_agent(d.pop("starting_agent"))

        agent_list = cls(
            agents=agents,
            org=org,
            org_agents=org_agents,
            starting_agent=starting_agent,
        )

        agent_list.additional_properties = d
        return agent_list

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
