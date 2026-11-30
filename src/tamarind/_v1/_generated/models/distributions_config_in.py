from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.distributions_config_in_view import DistributionsConfigInView
from ..types import UNSET, Unset

T = TypeVar("T", bound="DistributionsConfigIn")


@_attrs_define
class DistributionsConfigIn:
    """
    Attributes:
        bins (int | Unset):  Default: 10.
        shared_axis (bool | None | Unset):
        view (DistributionsConfigInView | Unset):  Default: DistributionsConfigInView.BARS.
    """

    bins: int | Unset = 10
    shared_axis: bool | None | Unset = UNSET
    view: DistributionsConfigInView | Unset = DistributionsConfigInView.BARS

    def to_dict(self) -> dict[str, Any]:
        bins = self.bins

        shared_axis: bool | None | Unset
        if isinstance(self.shared_axis, Unset):
            shared_axis = UNSET
        else:
            shared_axis = self.shared_axis

        view: str | Unset = UNSET
        if not isinstance(self.view, Unset):
            view = self.view.value

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if bins is not UNSET:
            field_dict["bins"] = bins
        if shared_axis is not UNSET:
            field_dict["sharedAxis"] = shared_axis
        if view is not UNSET:
            field_dict["view"] = view

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        bins = d.pop("bins", UNSET)

        def _parse_shared_axis(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        shared_axis = _parse_shared_axis(d.pop("sharedAxis", UNSET))

        _view = d.pop("view", UNSET)
        view: DistributionsConfigInView | Unset
        if isinstance(_view, Unset):
            view = UNSET
        else:
            view = DistributionsConfigInView(_view)

        distributions_config_in = cls(
            bins=bins,
            shared_axis=shared_axis,
            view=view,
        )

        return distributions_config_in
