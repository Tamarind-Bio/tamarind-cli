from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.validate_agent_body_definition import ValidateAgentBodyDefinition


T = TypeVar("T", bound="ValidateAgentBody")


@_attrs_define
class ValidateAgentBody:
    """
    Attributes:
        definition (ValidateAgentBodyDefinition): What the save would send: the whole definition, or only what changes
            with `partial`.
        agent_id (None | str | Unset): The agent the save is for: a saved agent's id, `tamarind` for the Tamarind agent,
            or left out for a new agent.
        expected_version (int | None | Unset): The version the save would name, as `updateAgent` and
            `updateTamarindAgent` take it.
        partial (bool | Unset): For a saved agent: `definition` is only what changes, as `updateAgent` takes it.
            Default: False.
    """

    definition: ValidateAgentBodyDefinition
    agent_id: None | str | Unset = UNSET
    expected_version: int | None | Unset = UNSET
    partial: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        definition = self.definition.to_dict()

        agent_id: None | str | Unset
        if isinstance(self.agent_id, Unset):
            agent_id = UNSET
        else:
            agent_id = self.agent_id

        expected_version: int | None | Unset
        if isinstance(self.expected_version, Unset):
            expected_version = UNSET
        else:
            expected_version = self.expected_version

        partial = self.partial

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "definition": definition,
            }
        )
        if agent_id is not UNSET:
            field_dict["agentId"] = agent_id
        if expected_version is not UNSET:
            field_dict["expectedVersion"] = expected_version
        if partial is not UNSET:
            field_dict["partial"] = partial

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.validate_agent_body_definition import ValidateAgentBodyDefinition

        d = dict(src_dict)
        definition = ValidateAgentBodyDefinition.from_dict(d.pop("definition"))

        def _parse_agent_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        agent_id = _parse_agent_id(d.pop("agentId", UNSET))

        def _parse_expected_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        expected_version = _parse_expected_version(d.pop("expectedVersion", UNSET))

        partial = d.pop("partial", UNSET)

        validate_agent_body = cls(
            definition=definition,
            agent_id=agent_id,
            expected_version=expected_version,
            partial=partial,
        )

        return validate_agent_body
