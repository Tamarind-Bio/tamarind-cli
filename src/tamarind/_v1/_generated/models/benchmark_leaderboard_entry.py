from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..models.benchmark_leaderboard_entry_task import BenchmarkLeaderboardEntryTask

if TYPE_CHECKING:
    from ..models.benchmark_leaderboard import BenchmarkLeaderboard


T = TypeVar("T", bound="BenchmarkLeaderboardEntry")


@_attrs_define
class BenchmarkLeaderboardEntry:
    """
    Attributes:
        benchmark_id (str):
        complete (bool): Whether no cell was still pending or running when the results were saved.
        current (bool): Whether the benchmark hasn't been edited since its results were saved.
        leaderboard (BenchmarkLeaderboard):
        name (str):
        revision (int): The benchmark revision the results were saved for.
        saved_at (datetime.datetime):
        snapshot_id (str): The saved results this leaderboard is from.
        task (BenchmarkLeaderboardEntryTask):
    """

    benchmark_id: str
    complete: bool
    current: bool
    leaderboard: BenchmarkLeaderboard
    name: str
    revision: int
    saved_at: datetime.datetime
    snapshot_id: str
    task: BenchmarkLeaderboardEntryTask

    def to_dict(self) -> dict[str, Any]:
        benchmark_id = self.benchmark_id

        complete = self.complete

        current = self.current

        leaderboard = self.leaderboard.to_dict()

        name = self.name

        revision = self.revision

        saved_at = self.saved_at.isoformat()

        snapshot_id = self.snapshot_id

        task = self.task.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "benchmarkId": benchmark_id,
                "complete": complete,
                "current": current,
                "leaderboard": leaderboard,
                "name": name,
                "revision": revision,
                "savedAt": saved_at,
                "snapshotId": snapshot_id,
                "task": task,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_leaderboard import BenchmarkLeaderboard

        d = dict(src_dict)
        benchmark_id = d.pop("benchmarkId")

        complete = d.pop("complete")

        current = d.pop("current")

        leaderboard = BenchmarkLeaderboard.from_dict(d.pop("leaderboard"))

        name = d.pop("name")

        revision = d.pop("revision")

        saved_at = isoparse(d.pop("savedAt"))

        snapshot_id = d.pop("snapshotId")

        task = BenchmarkLeaderboardEntryTask(d.pop("task"))

        benchmark_leaderboard_entry = cls(
            benchmark_id=benchmark_id,
            complete=complete,
            current=current,
            leaderboard=leaderboard,
            name=name,
            revision=revision,
            saved_at=saved_at,
            snapshot_id=snapshot_id,
            task=task,
        )

        return benchmark_leaderboard_entry
