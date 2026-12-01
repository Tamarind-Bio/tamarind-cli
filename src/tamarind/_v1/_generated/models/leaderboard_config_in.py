from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.leaderboard_config_in_dir import LeaderboardConfigInDir
from ..models.leaderboard_config_in_star import LeaderboardConfigInStar
from ..types import UNSET, Unset

T = TypeVar("T", bound="LeaderboardConfigIn")


@_attrs_define
class LeaderboardConfigIn:
    """
    Attributes:
        dir_ (LeaderboardConfigInDir | Unset):  Default: LeaderboardConfigInDir.BEST.
        sort_by (None | str | Unset):
        star (LeaderboardConfigInStar | Unset):  Default: LeaderboardConfigInStar.RANK1.
    """

    dir_: LeaderboardConfigInDir | Unset = LeaderboardConfigInDir.BEST
    sort_by: None | str | Unset = UNSET
    star: LeaderboardConfigInStar | Unset = LeaderboardConfigInStar.RANK1

    def to_dict(self) -> dict[str, Any]:
        dir_: str | Unset = UNSET
        if not isinstance(self.dir_, Unset):
            dir_ = self.dir_.value

        sort_by: None | str | Unset
        if isinstance(self.sort_by, Unset):
            sort_by = UNSET
        else:
            sort_by = self.sort_by

        star: str | Unset = UNSET
        if not isinstance(self.star, Unset):
            star = self.star.value

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if dir_ is not UNSET:
            field_dict["dir"] = dir_
        if sort_by is not UNSET:
            field_dict["sortBy"] = sort_by
        if star is not UNSET:
            field_dict["star"] = star

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _dir_ = d.pop("dir", UNSET)
        dir_: LeaderboardConfigInDir | Unset
        if isinstance(_dir_, Unset):
            dir_ = UNSET
        else:
            dir_ = LeaderboardConfigInDir(_dir_)

        def _parse_sort_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        sort_by = _parse_sort_by(d.pop("sortBy", UNSET))

        _star = d.pop("star", UNSET)
        star: LeaderboardConfigInStar | Unset
        if isinstance(_star, Unset):
            star = UNSET
        else:
            star = LeaderboardConfigInStar(_star)

        leaderboard_config_in = cls(
            dir_=dir_,
            sort_by=sort_by,
            star=star,
        )

        return leaderboard_config_in
