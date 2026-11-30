from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.board_config_in_bestinrow import BoardConfigInBestinrow
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.board_sort_in import BoardSortIn


T = TypeVar("T", bound="BoardConfigIn")


@_attrs_define
class BoardConfigIn:
    """The Results board's opening view.

    Attributes:
        best_in_row (BoardConfigInBestinrow | Unset):  Default: BoardConfigInBestinrow.UNIQUE.
        hidden_metrics (list[str] | Unset):
        sort (BoardSortIn | None | Unset):
    """

    best_in_row: BoardConfigInBestinrow | Unset = BoardConfigInBestinrow.UNIQUE
    hidden_metrics: list[str] | Unset = UNSET
    sort: BoardSortIn | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.board_sort_in import BoardSortIn

        best_in_row: str | Unset = UNSET
        if not isinstance(self.best_in_row, Unset):
            best_in_row = self.best_in_row.value

        hidden_metrics: list[str] | Unset = UNSET
        if not isinstance(self.hidden_metrics, Unset):
            hidden_metrics = self.hidden_metrics

        sort: dict[str, Any] | None | Unset
        if isinstance(self.sort, Unset):
            sort = UNSET
        elif isinstance(self.sort, BoardSortIn):
            sort = self.sort.to_dict()
        else:
            sort = self.sort

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if best_in_row is not UNSET:
            field_dict["bestInRow"] = best_in_row
        if hidden_metrics is not UNSET:
            field_dict["hiddenMetrics"] = hidden_metrics
        if sort is not UNSET:
            field_dict["sort"] = sort

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.board_sort_in import BoardSortIn

        d = dict(src_dict)
        _best_in_row = d.pop("bestInRow", UNSET)
        best_in_row: BoardConfigInBestinrow | Unset
        if isinstance(_best_in_row, Unset):
            best_in_row = UNSET
        else:
            best_in_row = BoardConfigInBestinrow(_best_in_row)

        hidden_metrics = cast(list[str], d.pop("hiddenMetrics", UNSET))

        def _parse_sort(data: object) -> BoardSortIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                sort_type_0 = BoardSortIn.from_dict(data)

                return sort_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BoardSortIn | None | Unset, data)

        sort = _parse_sort(d.pop("sort", UNSET))

        board_config_in = cls(
            best_in_row=best_in_row,
            hidden_metrics=hidden_metrics,
            sort=sort,
        )

        return board_config_in
