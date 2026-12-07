from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="UpdateBenchmarkRequestRouting")


@_attrs_define
class UpdateBenchmarkRequestRouting:
    """Optional routing outcome. Inputs and matching methods are inferred internally.

    Attributes:
        primary_metric (None | str | Unset): Key of a ranked metric with known direction. Optional when the leaderboard
            or sole ranked metric defines it.
    """

    primary_metric: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        primary_metric: None | str | Unset
        if isinstance(self.primary_metric, Unset):
            primary_metric = UNSET
        else:
            primary_metric = self.primary_metric

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if primary_metric is not UNSET:
            field_dict["primaryMetric"] = primary_metric

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_primary_metric(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        primary_metric = _parse_primary_metric(d.pop("primaryMetric", UNSET))

        update_benchmark_request_routing = cls(
            primary_metric=primary_metric,
        )

        return update_benchmark_request_routing
