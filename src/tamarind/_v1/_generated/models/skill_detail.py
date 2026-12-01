from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.skill_detail_file_sizes import SkillDetailFileSizes
    from ..models.skill_detail_files import SkillDetailFiles
    from ..models.skill_detail_skill import SkillDetailSkill
    from ..models.skill_detail_version import SkillDetailVersion


T = TypeVar("T", bound="SkillDetail")


@_attrs_define
class SkillDetail:
    """One skill, one of its versions and its files, as the agent service stores it, in snake_case.

    Attributes:
        file_sizes (SkillDetailFileSizes): Each file's size in bytes, by path.
        files (SkillDetailFiles): Each file's text by path, when `files_inline`; empty otherwise.
        files_inline (bool): False for a skill over the inline limit (2 MB): `files` is then empty. Change one with
            `updateSkill`'s `keepFiles`.
        skill (SkillDetailSkill): The skill.
        version (SkillDetailVersion): The version read: the latest, or the one `version` names.
    """

    file_sizes: SkillDetailFileSizes
    files: SkillDetailFiles
    files_inline: bool
    skill: SkillDetailSkill
    version: SkillDetailVersion
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        file_sizes = self.file_sizes.to_dict()

        files = self.files.to_dict()

        files_inline = self.files_inline

        skill = self.skill.to_dict()

        version = self.version.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "file_sizes": file_sizes,
                "files": files,
                "files_inline": files_inline,
                "skill": skill,
                "version": version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.skill_detail_file_sizes import SkillDetailFileSizes
        from ..models.skill_detail_files import SkillDetailFiles
        from ..models.skill_detail_skill import SkillDetailSkill
        from ..models.skill_detail_version import SkillDetailVersion

        d = dict(src_dict)
        file_sizes = SkillDetailFileSizes.from_dict(d.pop("file_sizes"))

        files = SkillDetailFiles.from_dict(d.pop("files"))

        files_inline = d.pop("files_inline")

        skill = SkillDetailSkill.from_dict(d.pop("skill"))

        version = SkillDetailVersion.from_dict(d.pop("version"))

        skill_detail = cls(
            file_sizes=file_sizes,
            files=files,
            files_inline=files_inline,
            skill=skill,
            version=version,
        )

        skill_detail.additional_properties = d
        return skill_detail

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
