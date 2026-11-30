from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.benchmark_estimate import BenchmarkEstimate
    from ..models.benchmark_launch_skipped_item import BenchmarkLaunchSkippedItem


T = TypeVar("T", bound="BenchmarkLaunch")


@_attrs_define
class BenchmarkLaunch:
    """What a create, update or run launched.

    Attributes:
        cells (int): The results it will compute.
        error (None | str):
        estimate (BenchmarkEstimate | None):
        launched (bool):
        reason (None | str): Why it launched, or why not (`launch_in_progress`, `budget_exceeded`, …).
        run_id (None | str): The run it started.
        skipped (list[BenchmarkLaunchSkippedItem]): Results it didn't start, and why.
    """

    cells: int
    error: None | str
    estimate: BenchmarkEstimate | None
    launched: bool
    reason: None | str
    run_id: None | str
    skipped: list[BenchmarkLaunchSkippedItem]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.benchmark_estimate import BenchmarkEstimate

        cells = self.cells

        error: None | str
        error = self.error

        estimate: dict[str, Any] | None
        if isinstance(self.estimate, BenchmarkEstimate):
            estimate = self.estimate.to_dict()
        else:
            estimate = self.estimate

        launched = self.launched

        reason: None | str
        reason = self.reason

        run_id: None | str
        run_id = self.run_id

        skipped = []
        for skipped_item_data in self.skipped:
            skipped_item = skipped_item_data.to_dict()
            skipped.append(skipped_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "cells": cells,
                "error": error,
                "estimate": estimate,
                "launched": launched,
                "reason": reason,
                "runId": run_id,
                "skipped": skipped,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_estimate import BenchmarkEstimate
        from ..models.benchmark_launch_skipped_item import BenchmarkLaunchSkippedItem

        d = dict(src_dict)
        cells = d.pop("cells")

        def _parse_error(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        error = _parse_error(d.pop("error"))

        def _parse_estimate(data: object) -> BenchmarkEstimate | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                estimate_type_0 = BenchmarkEstimate.from_dict(data)

                return estimate_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BenchmarkEstimate | None, data)

        estimate = _parse_estimate(d.pop("estimate"))

        launched = d.pop("launched")

        def _parse_reason(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        reason = _parse_reason(d.pop("reason"))

        def _parse_run_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        run_id = _parse_run_id(d.pop("runId"))

        skipped = []
        _skipped = d.pop("skipped")
        for skipped_item_data in _skipped:
            skipped_item = BenchmarkLaunchSkippedItem.from_dict(skipped_item_data)

            skipped.append(skipped_item)

        benchmark_launch = cls(
            cells=cells,
            error=error,
            estimate=estimate,
            launched=launched,
            reason=reason,
            run_id=run_id,
            skipped=skipped,
        )

        benchmark_launch.additional_properties = d
        return benchmark_launch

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
