from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.benchmark_leaderboard_metrics_item_values_additional_property import (
        BenchmarkLeaderboardMetricsItemValuesAdditionalProperty,
    )


T = TypeVar("T", bound="BenchmarkLeaderboardMetricsItemValues")


@_attrs_define
class BenchmarkLeaderboardMetricsItemValues:
    """Each model's result, by model `key`."""

    additional_properties: dict[str, BenchmarkLeaderboardMetricsItemValuesAdditionalProperty] = (
        _attrs_field(init=False, factory=dict)
    )

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            field_dict[prop_name] = prop.to_dict()

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_leaderboard_metrics_item_values_additional_property import (
            BenchmarkLeaderboardMetricsItemValuesAdditionalProperty,
        )

        d = dict(src_dict)
        benchmark_leaderboard_metrics_item_values = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():
            additional_property = BenchmarkLeaderboardMetricsItemValuesAdditionalProperty.from_dict(
                prop_dict
            )

            additional_properties[prop_name] = additional_property

        benchmark_leaderboard_metrics_item_values.additional_properties = additional_properties
        return benchmark_leaderboard_metrics_item_values

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> BenchmarkLeaderboardMetricsItemValuesAdditionalProperty:
        return self.additional_properties[key]

    def __setitem__(
        self, key: str, value: BenchmarkLeaderboardMetricsItemValuesAdditionalProperty
    ) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
