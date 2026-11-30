from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.color_tier_in_color import ColorTierInColor
from ..types import UNSET, Unset

T = TypeVar("T", bound="ColorTierIn")


@_attrs_define
class ColorTierIn:
    """One cutoff tier: values >= `min` (or <= `max`) take its colour; the strictest tier a value reaches wins.

    Attributes:
        color (ColorTierInColor):
        label (str):
        max_ (float | None | Unset):
        min_ (float | None | Unset):
    """

    color: ColorTierInColor
    label: str
    max_: float | None | Unset = UNSET
    min_: float | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        color = self.color.value

        label = self.label

        max_: float | None | Unset
        if isinstance(self.max_, Unset):
            max_ = UNSET
        else:
            max_ = self.max_

        min_: float | None | Unset
        if isinstance(self.min_, Unset):
            min_ = UNSET
        else:
            min_ = self.min_

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "color": color,
                "label": label,
            }
        )
        if max_ is not UNSET:
            field_dict["max"] = max_
        if min_ is not UNSET:
            field_dict["min"] = min_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        color = ColorTierInColor(d.pop("color"))

        label = d.pop("label")

        def _parse_max_(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        max_ = _parse_max_(d.pop("max", UNSET))

        def _parse_min_(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        min_ = _parse_min_(d.pop("min", UNSET))

        color_tier_in = cls(
            color=color,
            label=label,
            max_=max_,
            min_=min_,
        )

        return color_tier_in
