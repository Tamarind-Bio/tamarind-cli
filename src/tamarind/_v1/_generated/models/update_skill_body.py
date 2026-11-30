from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.keep_files import KeepFiles
    from ..models.update_skill_body_files import UpdateSkillBodyFiles


T = TypeVar("T", bound="UpdateSkillBody")


@_attrs_define
class UpdateSkillBody:
    """
    Attributes:
        expected_version (int): The `version.version` you read.
        skill_md (str):
        files (UpdateSkillBodyFiles | Unset):
        keep_files (KeepFiles | None | Unset): Files to keep as they are in a saved version, by path, instead of sent.
    """

    expected_version: int
    skill_md: str
    files: UpdateSkillBodyFiles | Unset = UNSET
    keep_files: KeepFiles | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.keep_files import KeepFiles

        expected_version = self.expected_version

        skill_md = self.skill_md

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

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "expectedVersion": expected_version,
                "skillMd": skill_md,
            }
        )
        if files is not UNSET:
            field_dict["files"] = files
        if keep_files is not UNSET:
            field_dict["keepFiles"] = keep_files

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.keep_files import KeepFiles
        from ..models.update_skill_body_files import UpdateSkillBodyFiles

        d = dict(src_dict)
        expected_version = d.pop("expectedVersion")

        skill_md = d.pop("skillMd")

        _files = d.pop("files", UNSET)
        files: UpdateSkillBodyFiles | Unset
        if isinstance(_files, Unset):
            files = UNSET
        else:
            files = UpdateSkillBodyFiles.from_dict(_files)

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

        update_skill_body = cls(
            expected_version=expected_version,
            skill_md=skill_md,
            files=files,
            keep_files=keep_files,
        )

        return update_skill_body
