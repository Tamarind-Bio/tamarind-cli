from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.board_sort_in_dir import BoardSortInDir
from ..types import UNSET, Unset

T = TypeVar("T", bound="BoardSortIn")


@_attrs_define
class BoardSortIn:
    """
    Attributes:
        key (str):
        dir_ (BoardSortInDir | Unset):  Default: BoardSortInDir.ASC.
    """

    key: str
    dir_: BoardSortInDir | Unset = BoardSortInDir.ASC

    def to_dict(self) -> dict[str, Any]:
        key = self.key

        dir_: str | Unset = UNSET
        if not isinstance(self.dir_, Unset):
            dir_ = self.dir_.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "key": key,
            }
        )
        if dir_ is not UNSET:
            field_dict["dir"] = dir_

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        key = d.pop("key")

        _dir_ = d.pop("dir", UNSET)
        dir_: BoardSortInDir | Unset
        if isinstance(_dir_, Unset):
            dir_ = UNSET
        else:
            dir_ = BoardSortInDir(_dir_)

        board_sort_in = cls(
            key=key,
            dir_=dir_,
        )

        return board_sort_in
