from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="IntervalsConfigIn")


@_attrs_define
class IntervalsConfigIn:
    """Confidence intervals on the leaderboard's values (a percentile bootstrap over the inputs), and optionally each
    model's paired difference against a baseline model. Left out, nothing changes and no interval is computed.

        Attributes:
            baseline (None | str | Unset):
            level (float | Unset):  Default: 0.95.
    """

    baseline: None | str | Unset = UNSET
    level: float | Unset = 0.95

    def to_dict(self) -> dict[str, Any]:
        baseline: None | str | Unset
        if isinstance(self.baseline, Unset):
            baseline = UNSET
        else:
            baseline = self.baseline

        level = self.level

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if baseline is not UNSET:
            field_dict["baseline"] = baseline
        if level is not UNSET:
            field_dict["level"] = level

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_baseline(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        baseline = _parse_baseline(d.pop("baseline", UNSET))

        level = d.pop("level", UNSET)

        intervals_config_in = cls(
            baseline=baseline,
            level=level,
        )

        return intervals_config_in
