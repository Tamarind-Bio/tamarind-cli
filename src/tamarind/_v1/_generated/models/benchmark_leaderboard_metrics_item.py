from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.benchmark_leaderboard_metrics_item_better_type_0 import (
    BenchmarkLeaderboardMetricsItemBetterType0,
)

if TYPE_CHECKING:
    from ..models.benchmark_leaderboard_metrics_item_values import (
        BenchmarkLeaderboardMetricsItemValues,
    )


T = TypeVar("T", bound="BenchmarkLeaderboardMetricsItem")


@_attrs_define
class BenchmarkLeaderboardMetricsItem:
    """
    Attributes:
        best (list[str]): The models ranked first: several on a tie.
        better (BenchmarkLeaderboardMetricsItemBetterType0 | None):
        key (str):
        label (None | str):
        ranked (bool | None):
        values (BenchmarkLeaderboardMetricsItemValues): Each model's result, by model `key`.
    """

    best: list[str]
    better: BenchmarkLeaderboardMetricsItemBetterType0 | None
    key: str
    label: None | str
    ranked: bool | None
    values: BenchmarkLeaderboardMetricsItemValues
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        best = self.best

        better: None | str
        if isinstance(self.better, BenchmarkLeaderboardMetricsItemBetterType0):
            better = self.better.value
        else:
            better = self.better

        key = self.key

        label: None | str
        label = self.label

        ranked: bool | None
        ranked = self.ranked

        values = self.values.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "best": best,
                "better": better,
                "key": key,
                "label": label,
                "ranked": ranked,
                "values": values,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_leaderboard_metrics_item_values import (
            BenchmarkLeaderboardMetricsItemValues,
        )

        d = dict(src_dict)
        best = cast(list[str], d.pop("best"))

        def _parse_better(data: object) -> BenchmarkLeaderboardMetricsItemBetterType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                better_type_0 = BenchmarkLeaderboardMetricsItemBetterType0(data)

                return better_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BenchmarkLeaderboardMetricsItemBetterType0 | None, data)

        better = _parse_better(d.pop("better"))

        key = d.pop("key")

        def _parse_label(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        label = _parse_label(d.pop("label"))

        def _parse_ranked(data: object) -> bool | None:
            if data is None:
                return data
            return cast(bool | None, data)

        ranked = _parse_ranked(d.pop("ranked"))

        values = BenchmarkLeaderboardMetricsItemValues.from_dict(d.pop("values"))

        benchmark_leaderboard_metrics_item = cls(
            best=best,
            better=better,
            key=key,
            label=label,
            ranked=ranked,
            values=values,
        )

        benchmark_leaderboard_metrics_item.additional_properties = d
        return benchmark_leaderboard_metrics_item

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
