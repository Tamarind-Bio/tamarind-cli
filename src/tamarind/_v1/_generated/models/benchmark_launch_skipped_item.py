from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="BenchmarkLaunchSkippedItem")


@_attrs_define
class BenchmarkLaunchSkippedItem:
    """
    Attributes:
        evaluator (None | str | Unset):
        model (None | str | Unset):
        reason (str | Unset):
        row (str | Unset):
    """

    evaluator: None | str | Unset = UNSET
    model: None | str | Unset = UNSET
    reason: str | Unset = UNSET
    row: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        evaluator: None | str | Unset
        if isinstance(self.evaluator, Unset):
            evaluator = UNSET
        else:
            evaluator = self.evaluator

        model: None | str | Unset
        if isinstance(self.model, Unset):
            model = UNSET
        else:
            model = self.model

        reason = self.reason

        row = self.row

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if evaluator is not UNSET:
            field_dict["evaluator"] = evaluator
        if model is not UNSET:
            field_dict["model"] = model
        if reason is not UNSET:
            field_dict["reason"] = reason
        if row is not UNSET:
            field_dict["row"] = row

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_evaluator(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        evaluator = _parse_evaluator(d.pop("evaluator", UNSET))

        def _parse_model(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        model = _parse_model(d.pop("model", UNSET))

        reason = d.pop("reason", UNSET)

        row = d.pop("row", UNSET)

        benchmark_launch_skipped_item = cls(
            evaluator=evaluator,
            model=model,
            reason=reason,
            row=row,
        )

        benchmark_launch_skipped_item.additional_properties = d
        return benchmark_launch_skipped_item

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
