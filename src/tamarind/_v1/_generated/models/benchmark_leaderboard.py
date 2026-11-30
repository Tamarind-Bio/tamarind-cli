from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.benchmark_leaderboard_metrics_item import BenchmarkLeaderboardMetricsItem
    from ..models.benchmark_leaderboard_models_item import BenchmarkLeaderboardModelsItem


T = TypeVar("T", bound="BenchmarkLeaderboard")


@_attrs_define
class BenchmarkLeaderboard:
    """
    Attributes:
        metrics (list[BenchmarkLeaderboardMetricsItem]):
        models (list[BenchmarkLeaderboardModelsItem]):
        primary (None | str):
        schema (str): The summary format, `leaderboard/v1`.
    """

    metrics: list[BenchmarkLeaderboardMetricsItem]
    models: list[BenchmarkLeaderboardModelsItem]
    primary: None | str
    schema: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        metrics = []
        for metrics_item_data in self.metrics:
            metrics_item = metrics_item_data.to_dict()
            metrics.append(metrics_item)

        models = []
        for models_item_data in self.models:
            models_item = models_item_data.to_dict()
            models.append(models_item)

        primary: None | str
        primary = self.primary

        schema = self.schema

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "metrics": metrics,
                "models": models,
                "primary": primary,
                "schema": schema,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_leaderboard_metrics_item import BenchmarkLeaderboardMetricsItem
        from ..models.benchmark_leaderboard_models_item import BenchmarkLeaderboardModelsItem

        d = dict(src_dict)
        metrics = []
        _metrics = d.pop("metrics")
        for metrics_item_data in _metrics:
            metrics_item = BenchmarkLeaderboardMetricsItem.from_dict(metrics_item_data)

            metrics.append(metrics_item)

        models = []
        _models = d.pop("models")
        for models_item_data in _models:
            models_item = BenchmarkLeaderboardModelsItem.from_dict(models_item_data)

            models.append(models_item)

        def _parse_primary(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        primary = _parse_primary(d.pop("primary"))

        schema = d.pop("schema")

        benchmark_leaderboard = cls(
            metrics=metrics,
            models=models,
            primary=primary,
            schema=schema,
        )

        benchmark_leaderboard.additional_properties = d
        return benchmark_leaderboard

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
