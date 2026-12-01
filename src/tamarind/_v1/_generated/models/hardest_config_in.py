from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.hardest_config_in_across import HardestConfigInAcross
from ..types import UNSET, Unset

T = TypeVar("T", bound="HardestConfigIn")


@_attrs_define
class HardestConfigIn:
    """The Hardest inputs tab's opening view.

    Attributes:
        across (HardestConfigInAcross | Unset):  Default: HardestConfigInAcross.MODEL.
        metric (None | str | Unset):
        model (None | str | Unset):
        n (int | Unset):  Default: 24.
    """

    across: HardestConfigInAcross | Unset = HardestConfigInAcross.MODEL
    metric: None | str | Unset = UNSET
    model: None | str | Unset = UNSET
    n: int | Unset = 24

    def to_dict(self) -> dict[str, Any]:
        across: str | Unset = UNSET
        if not isinstance(self.across, Unset):
            across = self.across.value

        metric: None | str | Unset
        if isinstance(self.metric, Unset):
            metric = UNSET
        else:
            metric = self.metric

        model: None | str | Unset
        if isinstance(self.model, Unset):
            model = UNSET
        else:
            model = self.model

        n = self.n

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if across is not UNSET:
            field_dict["across"] = across
        if metric is not UNSET:
            field_dict["metric"] = metric
        if model is not UNSET:
            field_dict["model"] = model
        if n is not UNSET:
            field_dict["n"] = n

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _across = d.pop("across", UNSET)
        across: HardestConfigInAcross | Unset
        if isinstance(_across, Unset):
            across = UNSET
        else:
            across = HardestConfigInAcross(_across)

        def _parse_metric(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        metric = _parse_metric(d.pop("metric", UNSET))

        def _parse_model(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        model = _parse_model(d.pop("model", UNSET))

        n = d.pop("n", UNSET)

        hardest_config_in = cls(
            across=across,
            metric=metric,
            model=model,
            n=n,
        )

        return hardest_config_in
