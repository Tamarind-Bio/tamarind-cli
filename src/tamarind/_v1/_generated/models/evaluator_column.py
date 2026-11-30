from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="EvaluatorColumn")


@_attrs_define
class EvaluatorColumn:
    """
    Attributes:
        column (str):
        evaluator (str):
    """

    column: str
    evaluator: str

    def to_dict(self) -> dict[str, Any]:
        column = self.column

        evaluator = self.evaluator

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "column": column,
                "evaluator": evaluator,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        column = d.pop("column")

        evaluator = d.pop("evaluator")

        evaluator_column = cls(
            column=column,
            evaluator=evaluator,
        )

        return evaluator_column
