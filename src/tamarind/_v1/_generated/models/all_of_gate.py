from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="AllOfGate")


@_attrs_define
class AllOfGate:
    """
    Attributes:
        metric (str):
        pass_ (str):
    """

    metric: str
    pass_: str

    def to_dict(self) -> dict[str, Any]:
        metric = self.metric

        pass_ = self.pass_

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "metric": metric,
                "pass": pass_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        metric = d.pop("metric")

        pass_ = d.pop("pass")

        all_of_gate = cls(
            metric=metric,
            pass_=pass_,
        )

        return all_of_gate
