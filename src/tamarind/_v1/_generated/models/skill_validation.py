from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.skill_validation_skill import SkillValidationSkill


T = TypeVar("T", bound="SkillValidation")


@_attrs_define
class SkillValidation:
    """A check of a skill, as the agent service answers it, in snake_case.

    Attributes:
        ok (bool): Whether the skill is valid, and with `save` whether the save would be accepted.
        problems (list[str]): Every problem found, each a sentence. Empty when `ok`.
        skill (SkillValidationSkill | Unset): When it is valid, the skill's `name`, `description` and `files` (its
            paths).
    """

    ok: bool
    problems: list[str]
    skill: SkillValidationSkill | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ok = self.ok

        problems = self.problems

        skill: dict[str, Any] | Unset = UNSET
        if not isinstance(self.skill, Unset):
            skill = self.skill.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ok": ok,
                "problems": problems,
            }
        )
        if skill is not UNSET:
            field_dict["skill"] = skill

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.skill_validation_skill import SkillValidationSkill

        d = dict(src_dict)
        ok = d.pop("ok")

        problems = cast(list[str], d.pop("problems"))

        _skill = d.pop("skill", UNSET)
        skill: SkillValidationSkill | Unset
        if isinstance(_skill, Unset):
            skill = UNSET
        else:
            skill = SkillValidationSkill.from_dict(_skill)

        skill_validation = cls(
            ok=ok,
            problems=problems,
            skill=skill,
        )

        skill_validation.additional_properties = d
        return skill_validation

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
