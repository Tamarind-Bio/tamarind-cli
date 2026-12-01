from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, TypeVar, cast

from attrs import define as _attrs_define

from ..models.violin_chart_in_level_type_0 import ViolinChartInLevelType0
from ..types import UNSET, Unset

T = TypeVar("T", bound="ViolinChartIn")


@_attrs_define
class ViolinChartIn:
    """The same values as `BoxChartIn`, drawn as a violin.

    Attributes:
        metric (str):
        type_ (Literal['violin']):
        group_by (None | str | Unset):
        level (None | Unset | ViolinChartInLevelType0):
        title (None | str | Unset):
    """

    metric: str
    type_: Literal["violin"]
    group_by: None | str | Unset = UNSET
    level: None | Unset | ViolinChartInLevelType0 = UNSET
    title: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        metric = self.metric

        type_ = self.type_

        group_by: None | str | Unset
        if isinstance(self.group_by, Unset):
            group_by = UNSET
        else:
            group_by = self.group_by

        level: None | str | Unset
        if isinstance(self.level, Unset):
            level = UNSET
        elif isinstance(self.level, ViolinChartInLevelType0):
            level = self.level.value
        else:
            level = self.level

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
        if group_by is not UNSET:
            field_dict["groupBy"] = group_by
        if level is not UNSET:
            field_dict["level"] = level
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        metric = d.pop("metric")

        type_ = cast(Literal["violin"], d.pop("type"))
        if type_ != "violin":
            raise ValueError(f"type must match const 'violin', got '{type_}'")

        def _parse_group_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_by = _parse_group_by(d.pop("groupBy", UNSET))

        def _parse_level(data: object) -> None | Unset | ViolinChartInLevelType0:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                level_type_0 = ViolinChartInLevelType0(data)

                return level_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | ViolinChartInLevelType0, data)

        level = _parse_level(d.pop("level", UNSET))

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        violin_chart_in = cls(
            metric=metric,
            type_=type_,
            group_by=group_by,
            level=level,
            title=title,
        )

        return violin_chart_in
