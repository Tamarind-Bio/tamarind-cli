from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.skill_saved_skill import SkillSavedSkill
    from ..models.skill_saved_version import SkillSavedVersion


T = TypeVar("T", bound="SkillSaved")


@_attrs_define
class SkillSaved:
    """The skill and the version just saved, as the agent service stores it, in snake_case.

    Attributes:
        skill (SkillSavedSkill): The skill.
        version (SkillSavedVersion): The version just saved.
    """

    skill: SkillSavedSkill
    version: SkillSavedVersion
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        skill = self.skill.to_dict()

        version = self.version.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "skill": skill,
                "version": version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.skill_saved_skill import SkillSavedSkill
        from ..models.skill_saved_version import SkillSavedVersion

        d = dict(src_dict)
        skill = SkillSavedSkill.from_dict(d.pop("skill"))

        version = SkillSavedVersion.from_dict(d.pop("version"))

        skill_saved = cls(
            skill=skill,
            version=version,
        )

        skill_saved.additional_properties = d
        return skill_saved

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
