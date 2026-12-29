from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.public_validate_config_request_config_type_1 import (
        PublicValidateConfigRequestConfigType1,
    )


T = TypeVar("T", bound="PublicValidateConfigRequest")


@_attrs_define
class PublicValidateConfigRequest:
    """
    Attributes:
        config (PublicValidateConfigRequestConfigType1 | str): The tool's `config.json`: its full text, or the same
            document as a JSON object.
    """

    config: PublicValidateConfigRequestConfigType1 | str

    def to_dict(self) -> dict[str, Any]:
        from ..models.public_validate_config_request_config_type_1 import (
            PublicValidateConfigRequestConfigType1,
        )

        config: dict[str, Any] | str
        if isinstance(self.config, PublicValidateConfigRequestConfigType1):
            config = self.config.to_dict()
        else:
            config = self.config

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "config": config,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.public_validate_config_request_config_type_1 import (
            PublicValidateConfigRequestConfigType1,
        )

        d = dict(src_dict)

        def _parse_config(data: object) -> PublicValidateConfigRequestConfigType1 | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                config_type_1 = PublicValidateConfigRequestConfigType1.from_dict(data)

                return config_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(PublicValidateConfigRequestConfigType1 | str, data)

        config = _parse_config(d.pop("config"))

        public_validate_config_request = cls(
            config=config,
        )

        return public_validate_config_request
