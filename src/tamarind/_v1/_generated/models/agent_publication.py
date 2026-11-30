from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.agent_publication_agent import AgentPublicationAgent


T = TypeVar("T", bound="AgentPublication")


@_attrs_define
class AgentPublication:
    """The agent after the change, as the agent service stores it, in snake_case.

    Attributes:
        agent (AgentPublicationAgent): The agent.
    """

    agent: AgentPublicationAgent
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        agent = self.agent.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "agent": agent,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.agent_publication_agent import AgentPublicationAgent

        d = dict(src_dict)
        agent = AgentPublicationAgent.from_dict(d.pop("agent"))

        agent_publication = cls(
            agent=agent,
        )

        agent_publication.additional_properties = d
        return agent_publication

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
