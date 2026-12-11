from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="PublicSetSecretEnvValueRequest")


@_attrs_define
class PublicSetSecretEnvValueRequest:
    """
    Attributes:
        value (str): The value: a non-empty string of at most 8 KiB with no NUL character. It is stored write-only and
            never returned by any route.
    """

    value: str

    def to_dict(self) -> dict[str, Any]:
        value = self.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "value": value,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        value = d.pop("value")

        public_set_secret_env_value_request = cls(
            value=value,
        )

        return public_set_secret_env_value_request
