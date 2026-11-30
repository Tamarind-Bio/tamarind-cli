from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.benchmark_results_items_item import BenchmarkResultsItemsItem
    from ..models.benchmark_results_result_schema import BenchmarkResultsResultSchema
    from ..models.benchmark_results_statistics import BenchmarkResultsStatistics
    from ..models.benchmark_results_subtasks_item import BenchmarkResultsSubtasksItem


T = TypeVar("T", bound="BenchmarkResults")


@_attrs_define
class BenchmarkResults:
    """One page of results (`format=json`).

    Attributes:
        items (list[BenchmarkResultsItemsItem]): One per row. A row split across pages carries `designsContinued: true`.
        next_cursor (None | str): Opaque. The next page's `cursor`, as it is; null on the last page.
        result_schema (BenchmarkResultsResultSchema): The columns of `items`.
        statistics (BenchmarkResultsStatistics): Each metric's statistics (`statistics=none`: left out).
        subtasks (list[BenchmarkResultsSubtasksItem] | Unset): Per subtask, when the benchmark has subtasks.
    """

    items: list[BenchmarkResultsItemsItem]
    next_cursor: None | str
    result_schema: BenchmarkResultsResultSchema
    statistics: BenchmarkResultsStatistics
    subtasks: list[BenchmarkResultsSubtasksItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        next_cursor: None | str
        next_cursor = self.next_cursor

        result_schema = self.result_schema.to_dict()

        statistics = self.statistics.to_dict()

        subtasks: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.subtasks, Unset):
            subtasks = []
            for subtasks_item_data in self.subtasks:
                subtasks_item = subtasks_item_data.to_dict()
                subtasks.append(subtasks_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "nextCursor": next_cursor,
                "resultSchema": result_schema,
                "statistics": statistics,
            }
        )
        if subtasks is not UNSET:
            field_dict["subtasks"] = subtasks

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_results_items_item import BenchmarkResultsItemsItem
        from ..models.benchmark_results_result_schema import BenchmarkResultsResultSchema
        from ..models.benchmark_results_statistics import BenchmarkResultsStatistics
        from ..models.benchmark_results_subtasks_item import BenchmarkResultsSubtasksItem

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = BenchmarkResultsItemsItem.from_dict(items_item_data)

            items.append(items_item)

        def _parse_next_cursor(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        next_cursor = _parse_next_cursor(d.pop("nextCursor"))

        result_schema = BenchmarkResultsResultSchema.from_dict(d.pop("resultSchema"))

        statistics = BenchmarkResultsStatistics.from_dict(d.pop("statistics"))

        _subtasks = d.pop("subtasks", UNSET)
        subtasks: list[BenchmarkResultsSubtasksItem] | Unset = UNSET
        if _subtasks is not UNSET:
            subtasks = []
            for subtasks_item_data in _subtasks:
                subtasks_item = BenchmarkResultsSubtasksItem.from_dict(subtasks_item_data)

                subtasks.append(subtasks_item)

        benchmark_results = cls(
            items=items,
            next_cursor=next_cursor,
            result_schema=result_schema,
            statistics=statistics,
            subtasks=subtasks,
        )

        benchmark_results.additional_properties = d
        return benchmark_results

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
