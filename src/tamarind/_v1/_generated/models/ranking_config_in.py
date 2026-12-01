from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..models.ranking_config_in_failed import RankingConfigInFailed
from ..models.ranking_config_in_rows_type_0 import RankingConfigInRowsType0
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.min_coverage import MinCoverage


T = TypeVar("T", bound="RankingConfigIn")


@_attrs_define
class RankingConfigIn:
    """Which rows a metric is computed on.

    `shared` (the default): the rows every ranked model has a value for, so no model is scored on easier rows.
    `own`: each model on all of its own rows (its `n` says how many). `{"minCoverage": x}`: shared rows over the
    models with values on at least that share of the rows; the others are shown on their own rows, unranked.
    `includeRunning`: a model still running takes part with the values it has, instead of sitting out.
    `failed`: `skip` (the default) leaves a row where the model's job failed or was stopped out of the comparison;
    `count` keeps it as one non-pass of a `pass_rate` metric (other aggregates and comparisons are unchanged).

        Attributes:
            failed (RankingConfigInFailed | Unset):  Default: RankingConfigInFailed.SKIP.
            include_running (bool | Unset):  Default: False.
            rows (MinCoverage | RankingConfigInRowsType0 | Unset):  Default: RankingConfigInRowsType0.SHARED.
    """

    failed: RankingConfigInFailed | Unset = RankingConfigInFailed.SKIP
    include_running: bool | Unset = False
    rows: MinCoverage | RankingConfigInRowsType0 | Unset = RankingConfigInRowsType0.SHARED

    def to_dict(self) -> dict[str, Any]:
        failed: str | Unset = UNSET
        if not isinstance(self.failed, Unset):
            failed = self.failed.value

        include_running = self.include_running

        rows: dict[str, Any] | str | Unset
        if isinstance(self.rows, Unset):
            rows = UNSET
        elif isinstance(self.rows, RankingConfigInRowsType0):
            rows = self.rows.value
        else:
            rows = self.rows.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if failed is not UNSET:
            field_dict["failed"] = failed
        if include_running is not UNSET:
            field_dict["includeRunning"] = include_running
        if rows is not UNSET:
            field_dict["rows"] = rows

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.min_coverage import MinCoverage

        d = dict(src_dict)
        _failed = d.pop("failed", UNSET)
        failed: RankingConfigInFailed | Unset
        if isinstance(_failed, Unset):
            failed = UNSET
        else:
            failed = RankingConfigInFailed(_failed)

        include_running = d.pop("includeRunning", UNSET)

        def _parse_rows(data: object) -> MinCoverage | RankingConfigInRowsType0 | Unset:
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                rows_type_0 = RankingConfigInRowsType0(data)

                return rows_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            rows_type_1 = MinCoverage.from_dict(data)

            return rows_type_1

        rows = _parse_rows(d.pop("rows", UNSET))

        ranking_config_in = cls(
            failed=failed,
            include_running=include_running,
            rows=rows,
        )

        return ranking_config_in
