from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="HeadToHeadConfigIn")


@_attrs_define
class HeadToHeadConfigIn:
    """
    Attributes:
        a (None | str | Unset):
        b (None | str | Unset):
        metric (None | str | Unset):
    """

    a: None | str | Unset = UNSET
    b: None | str | Unset = UNSET
    metric: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        a: None | str | Unset
        if isinstance(self.a, Unset):
            a = UNSET
        else:
            a = self.a

        b: None | str | Unset
        if isinstance(self.b, Unset):
            b = UNSET
        else:
            b = self.b

        metric: None | str | Unset
        if isinstance(self.metric, Unset):
            metric = UNSET
        else:
            metric = self.metric

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if a is not UNSET:
            field_dict["a"] = a
        if b is not UNSET:
            field_dict["b"] = b
        if metric is not UNSET:
            field_dict["metric"] = metric

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_a(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        a = _parse_a(d.pop("a", UNSET))

        def _parse_b(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        b = _parse_b(d.pop("b", UNSET))

        def _parse_metric(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        metric = _parse_metric(d.pop("metric", UNSET))

        head_to_head_config_in = cls(
            a=a,
            b=b,
            metric=metric,
        )

        return head_to_head_config_in
