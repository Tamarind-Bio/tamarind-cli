from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.from_model_output_chain_type_1 import FromModelOutputChainType1
from ..types import UNSET, Unset

T = TypeVar("T", bound="FromModelOutput")


@_attrs_define
class FromModelOutput:
    """
    Attributes:
        model_output (str):
        chain (FromModelOutputChainType1 | int | None | Unset):
    """

    model_output: str
    chain: FromModelOutputChainType1 | int | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        model_output = self.model_output

        chain: int | None | str | Unset
        if isinstance(self.chain, Unset):
            chain = UNSET
        elif isinstance(self.chain, FromModelOutputChainType1):
            chain = self.chain.value
        else:
            chain = self.chain

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "modelOutput": model_output,
            }
        )
        if chain is not UNSET:
            field_dict["chain"] = chain

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        model_output = d.pop("modelOutput")

        def _parse_chain(data: object) -> FromModelOutputChainType1 | int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                chain_type_1 = FromModelOutputChainType1(data)

                return chain_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(FromModelOutputChainType1 | int | None | Unset, data)

        chain = _parse_chain(d.pop("chain", UNSET))

        from_model_output = cls(
            model_output=model_output,
            chain=chain,
        )

        return from_model_output
