from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="KeepFiles")


@_attrs_define
class KeepFiles:
    """
    Attributes:
        paths (list[str]):
        version (int):
    """

    paths: list[str]
    version: int

    def to_dict(self) -> dict[str, Any]:
        paths = self.paths

        version = self.version

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "paths": paths,
                "version": version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        paths = cast(list[str], d.pop("paths"))

        version = d.pop("version")

        keep_files = cls(
            paths=paths,
            version=version,
        )

        return keep_files
