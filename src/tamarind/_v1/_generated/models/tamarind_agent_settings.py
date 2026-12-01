from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.tamarind_agent_settings_default import TamarindAgentSettingsDefault
    from ..models.tamarind_agent_settings_org_default_type_0 import (
        TamarindAgentSettingsOrgDefaultType0,
    )


T = TypeVar("T", bound="TamarindAgentSettings")


@_attrs_define
class TamarindAgentSettings:
    """Your settings for the Tamarind agent and your organization's beneath them, as the agent service stores it, in
    snake_case.

        Attributes:
            default (TamarindAgentSettingsDefault): Your own settings.
            org_default (None | TamarindAgentSettingsOrgDefaultType0): Your organization's settings, with its `org`; null
                outside an organization.
    """

    default: TamarindAgentSettingsDefault
    org_default: None | TamarindAgentSettingsOrgDefaultType0
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.tamarind_agent_settings_org_default_type_0 import (
            TamarindAgentSettingsOrgDefaultType0,
        )

        default = self.default.to_dict()

        org_default: dict[str, Any] | None
        if isinstance(self.org_default, TamarindAgentSettingsOrgDefaultType0):
            org_default = self.org_default.to_dict()
        else:
            org_default = self.org_default

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "default": default,
                "org_default": org_default,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.tamarind_agent_settings_default import TamarindAgentSettingsDefault
        from ..models.tamarind_agent_settings_org_default_type_0 import (
            TamarindAgentSettingsOrgDefaultType0,
        )

        d = dict(src_dict)
        default = TamarindAgentSettingsDefault.from_dict(d.pop("default"))

        def _parse_org_default(data: object) -> None | TamarindAgentSettingsOrgDefaultType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                org_default_type_0 = TamarindAgentSettingsOrgDefaultType0.from_dict(data)

                return org_default_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TamarindAgentSettingsOrgDefaultType0, data)

        org_default = _parse_org_default(d.pop("org_default"))

        tamarind_agent_settings = cls(
            default=default,
            org_default=org_default,
        )

        tamarind_agent_settings.additional_properties = d
        return tamarind_agent_settings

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
