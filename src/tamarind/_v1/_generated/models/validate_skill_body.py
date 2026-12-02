from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.keep_files import KeepFiles
    from ..models.validate_skill_body_files import ValidateSkillBodyFiles


T = TypeVar("T", bound="ValidateSkillBody")


@_attrs_define
class ValidateSkillBody:
    """
    Attributes:
        skill_md (str): The whole SKILL.md, starting with its `---` header.
        expected_version (int | None | Unset): With `skillId`: the `version.version` you read.
        files (ValidateSkillBodyFiles | Unset): The skill's other files, path to text.
        keep_files (KeepFiles | None | Unset): With `skillId`: files to keep from a saved version, as `updateSkill`
            takes it.
        save (bool | Unset): Also every check a save makes: its name, limits and version. Default: False.
        skill_id (None | str | Unset): With `save`: the skill the save is a new version of. Left out for a new skill.
    """

    skill_md: str
    expected_version: int | None | Unset = UNSET
    files: ValidateSkillBodyFiles | Unset = UNSET
    keep_files: KeepFiles | None | Unset = UNSET
    save: bool | Unset = False
    skill_id: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.keep_files import KeepFiles

        skill_md = self.skill_md

        expected_version: int | None | Unset
        if isinstance(self.expected_version, Unset):
            expected_version = UNSET
        else:
            expected_version = self.expected_version

        files: dict[str, Any] | Unset = UNSET
        if not isinstance(self.files, Unset):
            files = self.files.to_dict()

        keep_files: dict[str, Any] | None | Unset
        if isinstance(self.keep_files, Unset):
            keep_files = UNSET
        elif isinstance(self.keep_files, KeepFiles):
            keep_files = self.keep_files.to_dict()
        else:
            keep_files = self.keep_files

        save = self.save

        skill_id: None | str | Unset
        if isinstance(self.skill_id, Unset):
            skill_id = UNSET
        else:
            skill_id = self.skill_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "skillMd": skill_md,
            }
        )
        if expected_version is not UNSET:
            field_dict["expectedVersion"] = expected_version
        if files is not UNSET:
            field_dict["files"] = files
        if keep_files is not UNSET:
            field_dict["keepFiles"] = keep_files
        if save is not UNSET:
            field_dict["save"] = save
        if skill_id is not UNSET:
            field_dict["skillId"] = skill_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.keep_files import KeepFiles
        from ..models.validate_skill_body_files import ValidateSkillBodyFiles

        d = dict(src_dict)
        skill_md = d.pop("skillMd")

        def _parse_expected_version(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        expected_version = _parse_expected_version(d.pop("expectedVersion", UNSET))

        _files = d.pop("files", UNSET)
        files: ValidateSkillBodyFiles | Unset
        if isinstance(_files, Unset):
            files = UNSET
        else:
            files = ValidateSkillBodyFiles.from_dict(_files)

        def _parse_keep_files(data: object) -> KeepFiles | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                keep_files_type_0 = KeepFiles.from_dict(data)

                return keep_files_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(KeepFiles | None | Unset, data)

        keep_files = _parse_keep_files(d.pop("keepFiles", UNSET))

        save = d.pop("save", UNSET)

        def _parse_skill_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        skill_id = _parse_skill_id(d.pop("skillId", UNSET))

        validate_skill_body = cls(
            skill_md=skill_md,
            expected_version=expected_version,
            files=files,
            keep_files=keep_files,
            save=save,
            skill_id=skill_id,
        )

        return validate_skill_body
