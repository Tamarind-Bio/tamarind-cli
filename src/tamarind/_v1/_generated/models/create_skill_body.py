from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..models.create_skill_body_scope import CreateSkillBodyScope
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.create_skill_body_files import CreateSkillBodyFiles


T = TypeVar("T", bound="CreateSkillBody")


@_attrs_define
class CreateSkillBody:
    """
    Attributes:
        skill_md (str): The whole SKILL.md, starting with its `---` header.
        files (CreateSkillBodyFiles | Unset): The skill's other files, path to text.
        scope (CreateSkillBodyScope | Unset): `org` needs an organization admin, which an API key never is. Default:
            CreateSkillBodyScope.PERSONAL.
    """

    skill_md: str
    files: CreateSkillBodyFiles | Unset = UNSET
    scope: CreateSkillBodyScope | Unset = CreateSkillBodyScope.PERSONAL

    def to_dict(self) -> dict[str, Any]:
        skill_md = self.skill_md

        files: dict[str, Any] | Unset = UNSET
        if not isinstance(self.files, Unset):
            files = self.files.to_dict()

        scope: str | Unset = UNSET
        if not isinstance(self.scope, Unset):
            scope = self.scope.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "skillMd": skill_md,
            }
        )
        if files is not UNSET:
            field_dict["files"] = files
        if scope is not UNSET:
            field_dict["scope"] = scope

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.create_skill_body_files import CreateSkillBodyFiles

        d = dict(src_dict)
        skill_md = d.pop("skillMd")

        _files = d.pop("files", UNSET)
        files: CreateSkillBodyFiles | Unset
        if isinstance(_files, Unset):
            files = UNSET
        else:
            files = CreateSkillBodyFiles.from_dict(_files)

        _scope = d.pop("scope", UNSET)
        scope: CreateSkillBodyScope | Unset
        if isinstance(_scope, Unset):
            scope = UNSET
        else:
            scope = CreateSkillBodyScope(_scope)

        create_skill_body = cls(
            skill_md=skill_md,
            files=files,
            scope=scope,
        )

        return create_skill_body
