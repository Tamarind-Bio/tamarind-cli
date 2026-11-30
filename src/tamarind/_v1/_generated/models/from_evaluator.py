from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.from_evaluator_chain_type_1 import FromEvaluatorChainType1
from ..types import UNSET, Unset

T = TypeVar("T", bound="FromEvaluator")


@_attrs_define
class FromEvaluator:
    """
    Attributes:
        column (str):
        evaluator (str):
        chain (FromEvaluatorChainType1 | int | None | Unset):
    """

    column: str
    evaluator: str
    chain: FromEvaluatorChainType1 | int | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        column = self.column

        evaluator = self.evaluator

        chain: int | None | str | Unset
        if isinstance(self.chain, Unset):
            chain = UNSET
        elif isinstance(self.chain, FromEvaluatorChainType1):
            chain = self.chain.value
        else:
            chain = self.chain

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "column": column,
                "evaluator": evaluator,
            }
        )
        if chain is not UNSET:
            field_dict["chain"] = chain

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        column = d.pop("column")

        evaluator = d.pop("evaluator")

        def _parse_chain(data: object) -> FromEvaluatorChainType1 | int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                chain_type_1 = FromEvaluatorChainType1(data)

                return chain_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(FromEvaluatorChainType1 | int | None | Unset, data)

        chain = _parse_chain(d.pop("chain", UNSET))

        from_evaluator = cls(
            column=column,
            evaluator=evaluator,
            chain=chain,
        )

        return from_evaluator
