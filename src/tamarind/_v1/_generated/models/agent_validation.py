from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.agent_validation_changes_item import AgentValidationChangesItem
    from ..models.agent_validation_definition import AgentValidationDefinition


T = TypeVar("T", bound="AgentValidation")


@_attrs_define
class AgentValidation:
    """A check of a save of an agent, as the agent service answers it, in snake_case.

    Attributes:
        ok (bool): Whether the save would be accepted.
        problems (list[str]): Every reason it would be refused, each a sentence. Empty when `ok`.
        changes (list[AgentValidationChangesItem] | Unset): For a saved agent or the Tamarind agent: what the save would
            change, each with its `key`.
        definition (AgentValidationDefinition | Unset): For a saved agent or the Tamarind agent: what the save would
            store.
    """

    ok: bool
    problems: list[str]
    changes: list[AgentValidationChangesItem] | Unset = UNSET
    definition: AgentValidationDefinition | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ok = self.ok

        problems = self.problems

        changes: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.changes, Unset):
            changes = []
            for changes_item_data in self.changes:
                changes_item = changes_item_data.to_dict()
                changes.append(changes_item)

        definition: dict[str, Any] | Unset = UNSET
        if not isinstance(self.definition, Unset):
            definition = self.definition.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ok": ok,
                "problems": problems,
            }
        )
        if changes is not UNSET:
            field_dict["changes"] = changes
        if definition is not UNSET:
            field_dict["definition"] = definition

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.agent_validation_changes_item import AgentValidationChangesItem
        from ..models.agent_validation_definition import AgentValidationDefinition

        d = dict(src_dict)
        ok = d.pop("ok")

        problems = cast(list[str], d.pop("problems"))

        _changes = d.pop("changes", UNSET)
        changes: list[AgentValidationChangesItem] | Unset = UNSET
        if _changes is not UNSET:
            changes = []
            for changes_item_data in _changes:
                changes_item = AgentValidationChangesItem.from_dict(changes_item_data)

                changes.append(changes_item)

        _definition = d.pop("definition", UNSET)
        definition: AgentValidationDefinition | Unset
        if isinstance(_definition, Unset):
            definition = UNSET
        else:
            definition = AgentValidationDefinition.from_dict(_definition)

        agent_validation = cls(
            ok=ok,
            problems=problems,
            changes=changes,
            definition=definition,
        )

        agent_validation.additional_properties = d
        return agent_validation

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
