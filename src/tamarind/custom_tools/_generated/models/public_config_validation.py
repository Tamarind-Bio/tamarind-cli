from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.public_build_error import PublicBuildError


T = TypeVar("T", bound="PublicConfigValidation")


@_attrs_define
class PublicConfigValidation:
    """
    Attributes:
        errors (list[PublicBuildError]): The first problem found, empty when valid. Fix it and validate again to find
            any others.
        valid (bool): Whether a build would accept this `config.json`.
        warnings (list[PublicBuildError] | Unset): What a build accepts but changes or leaves the tool's results
            unusable, such as a memory rounded up or a `score` tool with no score column. Warnings for now; they will become
            errors.
    """

    errors: list[PublicBuildError]
    valid: bool
    warnings: list[PublicBuildError] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        errors = []
        for errors_item_data in self.errors:
            errors_item = errors_item_data.to_dict()
            errors.append(errors_item)

        valid = self.valid

        warnings: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.warnings, Unset):
            warnings = []
            for warnings_item_data in self.warnings:
                warnings_item = warnings_item_data.to_dict()
                warnings.append(warnings_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "errors": errors,
                "valid": valid,
            }
        )
        if warnings is not UNSET:
            field_dict["warnings"] = warnings

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.public_build_error import PublicBuildError

        d = dict(src_dict)
        errors = []
        _errors = d.pop("errors")
        for errors_item_data in _errors:
            errors_item = PublicBuildError.from_dict(errors_item_data)

            errors.append(errors_item)

        valid = d.pop("valid")

        _warnings = d.pop("warnings", UNSET)
        warnings: list[PublicBuildError] | Unset = UNSET
        if _warnings is not UNSET:
            warnings = []
            for warnings_item_data in _warnings:
                warnings_item = PublicBuildError.from_dict(warnings_item_data)

                warnings.append(warnings_item)

        public_config_validation = cls(
            errors=errors,
            valid=valid,
            warnings=warnings,
        )

        return public_config_validation
