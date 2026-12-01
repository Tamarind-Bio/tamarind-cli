from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.update_tamarind_agent_body_agent_type_0 import UpdateTamarindAgentBodyAgentType0
    from ..models.update_tamarind_agent_body_settings import UpdateTamarindAgentBodySettings


T = TypeVar("T", bound="UpdateTamarindAgentBody")


@_attrs_define
class UpdateTamarindAgentBody:
    """
    Attributes:
        expected_version (int): The `default.version` you read; 0 when it was never saved.
        settings (UpdateTamarindAgentBodySettings): The items it switches on or off, `{kind: {id: true|false}}`.
        agent (None | Unset | UpdateTamarindAgentBodyAgentType0): Its other settings. Left out, the saved ones are kept.
    """

    expected_version: int
    settings: UpdateTamarindAgentBodySettings
    agent: None | Unset | UpdateTamarindAgentBodyAgentType0 = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.update_tamarind_agent_body_agent_type_0 import (
            UpdateTamarindAgentBodyAgentType0,
        )

        expected_version = self.expected_version

        settings = self.settings.to_dict()

        agent: dict[str, Any] | None | Unset
        if isinstance(self.agent, Unset):
            agent = UNSET
        elif isinstance(self.agent, UpdateTamarindAgentBodyAgentType0):
            agent = self.agent.to_dict()
        else:
            agent = self.agent

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "expectedVersion": expected_version,
                "settings": settings,
            }
        )
        if agent is not UNSET:
            field_dict["agent"] = agent

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.update_tamarind_agent_body_agent_type_0 import (
            UpdateTamarindAgentBodyAgentType0,
        )
        from ..models.update_tamarind_agent_body_settings import UpdateTamarindAgentBodySettings

        d = dict(src_dict)
        expected_version = d.pop("expectedVersion")

        settings = UpdateTamarindAgentBodySettings.from_dict(d.pop("settings"))

        def _parse_agent(data: object) -> None | Unset | UpdateTamarindAgentBodyAgentType0:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                agent_type_0 = UpdateTamarindAgentBodyAgentType0.from_dict(data)

                return agent_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | UpdateTamarindAgentBodyAgentType0, data)

        agent = _parse_agent(d.pop("agent", UNSET))

        update_tamarind_agent_body = cls(
            expected_version=expected_version,
            settings=settings,
            agent=agent,
        )

        return update_tamarind_agent_body
