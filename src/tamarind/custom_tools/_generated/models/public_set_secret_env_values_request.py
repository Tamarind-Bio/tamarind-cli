from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.public_set_secret_env_values_request_values import (
        PublicSetSecretEnvValuesRequestValues,
    )


T = TypeVar("T", bound="PublicSetSecretEnvValuesRequest")


@_attrs_define
class PublicSetSecretEnvValuesRequest:
    """
    Attributes:
        values (PublicSetSecretEnvValuesRequestValues): Variable names mapped to their new values; `null` clears one.
            Applied as one write: every name and value is checked first, and nothing is saved if one is refused. Names not
            listed keep their values.
    """

    values: PublicSetSecretEnvValuesRequestValues

    def to_dict(self) -> dict[str, Any]:
        values = self.values.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "values": values,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.public_set_secret_env_values_request_values import (
            PublicSetSecretEnvValuesRequestValues,
        )

        d = dict(src_dict)
        values = PublicSetSecretEnvValuesRequestValues.from_dict(d.pop("values"))

        public_set_secret_env_values_request = cls(
            values=values,
        )

        return public_set_secret_env_values_request
