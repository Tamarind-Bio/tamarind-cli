from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.benchmark_leaderboard_entry import BenchmarkLeaderboardEntry


T = TypeVar("T", bound="BenchmarkLeaderboardList")


@_attrs_define
class BenchmarkLeaderboardList:
    """
    Attributes:
        items (list[BenchmarkLeaderboardEntry]):
        withheld (int): How many benchmarks were left out: their group isn't readable to you now, or their saved results
            were built under another score-sharing setting (queued to be saved again).
    """

    items: list[BenchmarkLeaderboardEntry]
    withheld: int

    def to_dict(self) -> dict[str, Any]:
        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        withheld = self.withheld

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "items": items,
                "withheld": withheld,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_leaderboard_entry import BenchmarkLeaderboardEntry

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = BenchmarkLeaderboardEntry.from_dict(items_item_data)

            items.append(items_item)

        withheld = d.pop("withheld")

        benchmark_leaderboard_list = cls(
            items=items,
            withheld=withheld,
        )

        return benchmark_leaderboard_list
