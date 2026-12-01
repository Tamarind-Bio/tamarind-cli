from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.skill_list_org_skills_item import SkillListOrgSkillsItem
    from ..models.skill_list_skills_item import SkillListSkillsItem


T = TypeVar("T", bound="SkillList")


@_attrs_define
class SkillList:
    """Your skills and your organization's, as the agent service stores it, in snake_case.

    Attributes:
        org (None | str): Your organization, or null outside one.
        org_skills (list[SkillListOrgSkillsItem]): Your organization's skills.
        skills (list[SkillListSkillsItem]): Your own skills.
    """

    org: None | str
    org_skills: list[SkillListOrgSkillsItem]
    skills: list[SkillListSkillsItem]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        org: None | str
        org = self.org

        org_skills = []
        for org_skills_item_data in self.org_skills:
            org_skills_item = org_skills_item_data.to_dict()
            org_skills.append(org_skills_item)

        skills = []
        for skills_item_data in self.skills:
            skills_item = skills_item_data.to_dict()
            skills.append(skills_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "org": org,
                "org_skills": org_skills,
                "skills": skills,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.skill_list_org_skills_item import SkillListOrgSkillsItem
        from ..models.skill_list_skills_item import SkillListSkillsItem

        d = dict(src_dict)

        def _parse_org(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        org = _parse_org(d.pop("org"))

        org_skills = []
        _org_skills = d.pop("org_skills")
        for org_skills_item_data in _org_skills:
            org_skills_item = SkillListOrgSkillsItem.from_dict(org_skills_item_data)

            org_skills.append(org_skills_item)

        skills = []
        _skills = d.pop("skills")
        for skills_item_data in _skills:
            skills_item = SkillListSkillsItem.from_dict(skills_item_data)

            skills.append(skills_item)

        skill_list = cls(
            org=org,
            org_skills=org_skills,
            skills=skills,
        )

        skill_list.additional_properties = d
        return skill_list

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
