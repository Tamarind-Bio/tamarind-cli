from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

T = TypeVar("T", bound="PublicSecretEnvStatus")


@_attrs_define
class PublicSecretEnvStatus:
    """
    Attributes:
        names (list[str]): The secret variables that have a saved value, sorted. Values are never returned.
    """

    names: list[str]

    def to_dict(self) -> dict[str, Any]:
        names = self.names

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "names": names,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        names = cast(list[str], d.pop("names"))

        public_secret_env_status = cls(
            names=names,
        )

        return public_secret_env_status
