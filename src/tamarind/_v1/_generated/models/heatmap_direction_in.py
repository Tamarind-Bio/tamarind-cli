from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.heatmap_direction_in_positiveif import HeatmapDirectionInPositiveif
from ..types import UNSET, Unset

T = TypeVar("T", bound="HeatmapDirectionIn")


@_attrs_define
class HeatmapDirectionIn:
    """A heatmap that reads the metric's direction on some rows and the reverse on the rest: the rows whose
    `byColumn` (a row property) is `positiveClass`, or reaches `threshold` (`positiveIf` ">=" or "<="), are the
    positive ones. E.g. ipTM against `binding = true`: on a binder the most confident model is best, on a non-binder
    the least. Rows with no value in the column stay uncoloured.

        Attributes:
            by_column (str):
            positive_class (None | str | Unset):
            positive_if (HeatmapDirectionInPositiveif | Unset):  Default: HeatmapDirectionInPositiveif.VALUE_0.
            threshold (float | None | Unset):
    """

    by_column: str
    positive_class: None | str | Unset = UNSET
    positive_if: HeatmapDirectionInPositiveif | Unset = HeatmapDirectionInPositiveif.VALUE_0
    threshold: float | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        by_column = self.by_column

        positive_class: None | str | Unset
        if isinstance(self.positive_class, Unset):
            positive_class = UNSET
        else:
            positive_class = self.positive_class

        positive_if: str | Unset = UNSET
        if not isinstance(self.positive_if, Unset):
            positive_if = self.positive_if.value

        threshold: float | None | Unset
        if isinstance(self.threshold, Unset):
            threshold = UNSET
        else:
            threshold = self.threshold

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "byColumn": by_column,
            }
        )
        if positive_class is not UNSET:
            field_dict["positiveClass"] = positive_class
        if positive_if is not UNSET:
            field_dict["positiveIf"] = positive_if
        if threshold is not UNSET:
            field_dict["threshold"] = threshold

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        by_column = d.pop("byColumn")

        def _parse_positive_class(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        positive_class = _parse_positive_class(d.pop("positiveClass", UNSET))

        _positive_if = d.pop("positiveIf", UNSET)
        positive_if: HeatmapDirectionInPositiveif | Unset
        if isinstance(_positive_if, Unset):
            positive_if = UNSET
        else:
            positive_if = HeatmapDirectionInPositiveif(_positive_if)

        def _parse_threshold(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        threshold = _parse_threshold(d.pop("threshold", UNSET))

        heatmap_direction_in = cls(
            by_column=by_column,
            positive_class=positive_class,
            positive_if=positive_if,
            threshold=threshold,
        )

        return heatmap_direction_in
