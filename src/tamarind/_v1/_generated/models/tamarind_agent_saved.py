from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.tamarind_agent_saved_default import TamarindAgentSavedDefault


T = TypeVar("T", bound="TamarindAgentSaved")


@_attrs_define
class TamarindAgentSaved:
    """Your settings for the Tamarind agent as saved, as the agent service stores it, in snake_case.

    Attributes:
        default (TamarindAgentSavedDefault): Your own settings.
    """

    default: TamarindAgentSavedDefault
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        default = self.default.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "default": default,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.tamarind_agent_saved_default import TamarindAgentSavedDefault

        d = dict(src_dict)
        default = TamarindAgentSavedDefault.from_dict(d.pop("default"))

        tamarind_agent_saved = cls(
            default=default,
        )

        tamarind_agent_saved.additional_properties = d
        return tamarind_agent_saved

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
