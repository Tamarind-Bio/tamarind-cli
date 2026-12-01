from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.update_agent_body_definition import UpdateAgentBodyDefinition


T = TypeVar("T", bound="UpdateAgentBody")


@_attrs_define
class UpdateAgentBody:
    """
    Attributes:
        definition (UpdateAgentBodyDefinition): Only what changes: a key left out keeps what is saved.
        expected_version (int): The `version.version` you read.
    """

    definition: UpdateAgentBodyDefinition
    expected_version: int

    def to_dict(self) -> dict[str, Any]:
        definition = self.definition.to_dict()

        expected_version = self.expected_version

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "definition": definition,
                "expectedVersion": expected_version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.update_agent_body_definition import UpdateAgentBodyDefinition

        d = dict(src_dict)
        definition = UpdateAgentBodyDefinition.from_dict(d.pop("definition"))

        expected_version = d.pop("expectedVersion")

        update_agent_body = cls(
            definition=definition,
            expected_version=expected_version,
        )

        return update_agent_body
