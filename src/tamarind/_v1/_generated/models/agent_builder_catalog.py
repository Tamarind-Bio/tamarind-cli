from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.agent_builder_catalog_capabilities_item import AgentBuilderCatalogCapabilitiesItem
    from ..models.agent_builder_catalog_models_item import AgentBuilderCatalogModelsItem
    from ..models.agent_builder_catalog_skills_item import AgentBuilderCatalogSkillsItem
    from ..models.agent_builder_catalog_subagents_item import AgentBuilderCatalogSubagentsItem


T = TypeVar("T", bound="AgentBuilderCatalog")


@_attrs_define
class AgentBuilderCatalog:
    """What the agent editor offers, as the agent service stores it, in snake_case.

    Attributes:
        capabilities (list[AgentBuilderCatalogCapabilitiesItem]): The capability groups, each with the tools it switches
            on.
        default_effort (str): The effort an agent that sets none gets.
        efforts (list[str]): The efforts an agent may start a chat on.
        skills (list[AgentBuilderCatalogSkillsItem]): The built-in skills.
        subagents (list[AgentBuilderCatalogSubagentsItem]): The built-in subagents.
        models (list[AgentBuilderCatalogModelsItem] | Unset): The models a Tamarind staff member may pick; absent for
            everyone else.
    """

    capabilities: list[AgentBuilderCatalogCapabilitiesItem]
    default_effort: str
    efforts: list[str]
    skills: list[AgentBuilderCatalogSkillsItem]
    subagents: list[AgentBuilderCatalogSubagentsItem]
    models: list[AgentBuilderCatalogModelsItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        capabilities = []
        for capabilities_item_data in self.capabilities:
            capabilities_item = capabilities_item_data.to_dict()
            capabilities.append(capabilities_item)

        default_effort = self.default_effort

        efforts = self.efforts

        skills = []
        for skills_item_data in self.skills:
            skills_item = skills_item_data.to_dict()
            skills.append(skills_item)

        subagents = []
        for subagents_item_data in self.subagents:
            subagents_item = subagents_item_data.to_dict()
            subagents.append(subagents_item)

        models: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.models, Unset):
            models = []
            for models_item_data in self.models:
                models_item = models_item_data.to_dict()
                models.append(models_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "capabilities": capabilities,
                "default_effort": default_effort,
                "efforts": efforts,
                "skills": skills,
                "subagents": subagents,
            }
        )
        if models is not UNSET:
            field_dict["models"] = models

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.agent_builder_catalog_capabilities_item import (
            AgentBuilderCatalogCapabilitiesItem,
        )
        from ..models.agent_builder_catalog_models_item import AgentBuilderCatalogModelsItem
        from ..models.agent_builder_catalog_skills_item import AgentBuilderCatalogSkillsItem
        from ..models.agent_builder_catalog_subagents_item import AgentBuilderCatalogSubagentsItem

        d = dict(src_dict)
        capabilities = []
        _capabilities = d.pop("capabilities")
        for capabilities_item_data in _capabilities:
            capabilities_item = AgentBuilderCatalogCapabilitiesItem.from_dict(
                capabilities_item_data
            )

            capabilities.append(capabilities_item)

        default_effort = d.pop("default_effort")

        efforts = cast(list[str], d.pop("efforts"))

        skills = []
        _skills = d.pop("skills")
        for skills_item_data in _skills:
            skills_item = AgentBuilderCatalogSkillsItem.from_dict(skills_item_data)

            skills.append(skills_item)

        subagents = []
        _subagents = d.pop("subagents")
        for subagents_item_data in _subagents:
            subagents_item = AgentBuilderCatalogSubagentsItem.from_dict(subagents_item_data)

            subagents.append(subagents_item)

        _models = d.pop("models", UNSET)
        models: list[AgentBuilderCatalogModelsItem] | Unset = UNSET
        if _models is not UNSET:
            models = []
            for models_item_data in _models:
                models_item = AgentBuilderCatalogModelsItem.from_dict(models_item_data)

                models.append(models_item)

        agent_builder_catalog = cls(
            capabilities=capabilities,
            default_effort=default_effort,
            efforts=efforts,
            skills=skills,
            subagents=subagents,
            models=models,
        )

        agent_builder_catalog.additional_properties = d
        return agent_builder_catalog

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
