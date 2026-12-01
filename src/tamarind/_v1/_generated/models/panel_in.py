from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.box_chart_in import BoxChartIn
    from ..models.confusion_chart_in import ConfusionChartIn
    from ..models.coverage_chart_in import CoverageChartIn
    from ..models.histogram_chart_in import HistogramChartIn
    from ..models.scatter_chart_in import ScatterChartIn
    from ..models.violin_chart_in import ViolinChartIn


T = TypeVar("T", bound="PanelIn")


@_attrs_define
class PanelIn:
    """
    Attributes:
        title (str):
        charts (list[BoxChartIn | ConfusionChartIn | CoverageChartIn | HistogramChartIn | ScatterChartIn |
            ViolinChartIn] | Unset):
    """

    title: str
    charts: (
        list[
            BoxChartIn
            | ConfusionChartIn
            | CoverageChartIn
            | HistogramChartIn
            | ScatterChartIn
            | ViolinChartIn
        ]
        | Unset
    ) = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.box_chart_in import BoxChartIn
        from ..models.confusion_chart_in import ConfusionChartIn
        from ..models.histogram_chart_in import HistogramChartIn
        from ..models.scatter_chart_in import ScatterChartIn
        from ..models.violin_chart_in import ViolinChartIn

        title = self.title

        charts: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.charts, Unset):
            charts = []
            for charts_item_data in self.charts:
                charts_item: dict[str, Any]
                if isinstance(charts_item_data, ScatterChartIn):
                    charts_item = charts_item_data.to_dict()
                elif isinstance(charts_item_data, HistogramChartIn):
                    charts_item = charts_item_data.to_dict()
                elif isinstance(charts_item_data, BoxChartIn):
                    charts_item = charts_item_data.to_dict()
                elif isinstance(charts_item_data, ViolinChartIn):
                    charts_item = charts_item_data.to_dict()
                elif isinstance(charts_item_data, ConfusionChartIn):
                    charts_item = charts_item_data.to_dict()
                else:
                    charts_item = charts_item_data.to_dict()

                charts.append(charts_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "title": title,
            }
        )
        if charts is not UNSET:
            field_dict["charts"] = charts

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.box_chart_in import BoxChartIn
        from ..models.confusion_chart_in import ConfusionChartIn
        from ..models.coverage_chart_in import CoverageChartIn
        from ..models.histogram_chart_in import HistogramChartIn
        from ..models.scatter_chart_in import ScatterChartIn
        from ..models.violin_chart_in import ViolinChartIn

        d = dict(src_dict)
        title = d.pop("title")

        _charts = d.pop("charts", UNSET)
        charts: (
            list[
                BoxChartIn
                | ConfusionChartIn
                | CoverageChartIn
                | HistogramChartIn
                | ScatterChartIn
                | ViolinChartIn
            ]
            | Unset
        ) = UNSET
        if _charts is not UNSET:
            charts = []
            for charts_item_data in _charts:

                def _parse_charts_item(
                    data: object,
                ) -> (
                    BoxChartIn
                    | ConfusionChartIn
                    | CoverageChartIn
                    | HistogramChartIn
                    | ScatterChartIn
                    | ViolinChartIn
                ):
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        charts_item_type_0 = ScatterChartIn.from_dict(data)

                        return charts_item_type_0
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        charts_item_type_1 = HistogramChartIn.from_dict(data)

                        return charts_item_type_1
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        charts_item_type_2 = BoxChartIn.from_dict(data)

                        return charts_item_type_2
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        charts_item_type_3 = ViolinChartIn.from_dict(data)

                        return charts_item_type_3
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    try:
                        if not isinstance(data, dict):
                            raise TypeError()
                        charts_item_type_4 = ConfusionChartIn.from_dict(data)

                        return charts_item_type_4
                    except (TypeError, ValueError, AttributeError, KeyError):
                        pass
                    if not isinstance(data, dict):
                        raise TypeError()
                    charts_item_type_5 = CoverageChartIn.from_dict(data)

                    return charts_item_type_5

                charts_item = _parse_charts_item(charts_item_data)

                charts.append(charts_item)

        panel_in = cls(
            title=title,
            charts=charts,
        )

        return panel_in
