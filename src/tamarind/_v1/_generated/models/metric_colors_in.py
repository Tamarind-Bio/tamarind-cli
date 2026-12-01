from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.metric_colors_in_mode import MetricColorsInMode
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.color_tier_in import ColorTierIn
    from ..models.heatmap_direction_in import HeatmapDirectionIn
    from ..models.heatmap_range_in import HeatmapRangeIn


T = TypeVar("T", bound="MetricColorsIn")


@_attrs_define
class MetricColorsIn:
    """How the Results board colours one metric: a row-wise heatmap, or cutoff tiers. A heatmap reads the metric's
    `better` on every row unless `direction` says to follow a row column, and scales each row on its own unless
    `range` fixes the scale.

        Attributes:
            direction (HeatmapDirectionIn | None | Unset):
            mode (MetricColorsInMode | Unset):  Default: MetricColorsInMode.HEATMAP.
            range_ (HeatmapRangeIn | None | Unset):
            tiers (list[ColorTierIn] | Unset):
    """

    direction: HeatmapDirectionIn | None | Unset = UNSET
    mode: MetricColorsInMode | Unset = MetricColorsInMode.HEATMAP
    range_: HeatmapRangeIn | None | Unset = UNSET
    tiers: list[ColorTierIn] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.heatmap_direction_in import HeatmapDirectionIn
        from ..models.heatmap_range_in import HeatmapRangeIn

        direction: dict[str, Any] | None | Unset
        if isinstance(self.direction, Unset):
            direction = UNSET
        elif isinstance(self.direction, HeatmapDirectionIn):
            direction = self.direction.to_dict()
        else:
            direction = self.direction

        mode: str | Unset = UNSET
        if not isinstance(self.mode, Unset):
            mode = self.mode.value

        range_: dict[str, Any] | None | Unset
        if isinstance(self.range_, Unset):
            range_ = UNSET
        elif isinstance(self.range_, HeatmapRangeIn):
            range_ = self.range_.to_dict()
        else:
            range_ = self.range_

        tiers: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.tiers, Unset):
            tiers = []
            for tiers_item_data in self.tiers:
                tiers_item = tiers_item_data.to_dict()
                tiers.append(tiers_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if direction is not UNSET:
            field_dict["direction"] = direction
        if mode is not UNSET:
            field_dict["mode"] = mode
        if range_ is not UNSET:
            field_dict["range"] = range_
        if tiers is not UNSET:
            field_dict["tiers"] = tiers

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.color_tier_in import ColorTierIn
        from ..models.heatmap_direction_in import HeatmapDirectionIn
        from ..models.heatmap_range_in import HeatmapRangeIn

        d = dict(src_dict)

        def _parse_direction(data: object) -> HeatmapDirectionIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                direction_type_0 = HeatmapDirectionIn.from_dict(data)

                return direction_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HeatmapDirectionIn | None | Unset, data)

        direction = _parse_direction(d.pop("direction", UNSET))

        _mode = d.pop("mode", UNSET)
        mode: MetricColorsInMode | Unset
        if isinstance(_mode, Unset):
            mode = UNSET
        else:
            mode = MetricColorsInMode(_mode)

        def _parse_range_(data: object) -> HeatmapRangeIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                range_type_0 = HeatmapRangeIn.from_dict(data)

                return range_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HeatmapRangeIn | None | Unset, data)

        range_ = _parse_range_(d.pop("range", UNSET))

        _tiers = d.pop("tiers", UNSET)
        tiers: list[ColorTierIn] | Unset = UNSET
        if _tiers is not UNSET:
            tiers = []
            for tiers_item_data in _tiers:
                tiers_item = ColorTierIn.from_dict(tiers_item_data)

                tiers.append(tiers_item)

        metric_colors_in = cls(
            direction=direction,
            mode=mode,
            range_=range_,
            tiers=tiers,
        )

        return metric_colors_in
