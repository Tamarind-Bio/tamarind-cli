from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.create_agent_body_definition import CreateAgentBodyDefinition


T = TypeVar("T", bound="CreateAgentBody")


@_attrs_define
class CreateAgentBody:
    """
    Attributes:
        definition (CreateAgentBodyDefinition): The agent's definition. Only `name` is required.
    """

    definition: CreateAgentBodyDefinition

    def to_dict(self) -> dict[str, Any]:
        definition = self.definition.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "definition": definition,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.create_agent_body_definition import CreateAgentBodyDefinition

        d = dict(src_dict)
        definition = CreateAgentBodyDefinition.from_dict(d.pop("definition"))

        create_agent_body = cls(
            definition=definition,
        )

        return create_agent_body
