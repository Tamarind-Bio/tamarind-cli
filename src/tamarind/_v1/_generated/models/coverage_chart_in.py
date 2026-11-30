from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="CoverageChartIn")


@_attrs_define
class CoverageChartIn:
    """A score comparison against a class (AUROC, mean difference, …) over only the units each model is confident
    about, swept over a cutoff: the metric over the units kept, and how many are kept. A unit is a group for a
    per-group metric (kept when any of its rows scores at or above the cutoff) and a row otherwise. `coverage` adds a
    readout of the metric over that fraction of units the model is most confident about (0.5: the most confident
    half).

        Attributes:
            metric (str):
            type_ (Literal['coverage']):
            coverage (float | None | Unset):
            title (None | str | Unset):
    """

    metric: str
    type_: Literal["coverage"]
    coverage: float | None | Unset = UNSET
    title: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        metric = self.metric

        type_ = self.type_

        coverage: float | None | Unset
        if isinstance(self.coverage, Unset):
            coverage = UNSET
        else:
            coverage = self.coverage

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "metric": metric,
                "type": type_,
            }
        )
        if coverage is not UNSET:
            field_dict["coverage"] = coverage
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        metric = d.pop("metric")

        type_ = cast(Literal["coverage"], d.pop("type"))
        if type_ != "coverage":
            raise ValueError(f"type must match const 'coverage', got '{type_}'")

        def _parse_coverage(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        coverage = _parse_coverage(d.pop("coverage", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        coverage_chart_in = cls(
            metric=metric,
            type_=type_,
            coverage=coverage,
            title=title,
        )

        return coverage_chart_in
