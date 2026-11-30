from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.analysis_config_in_designpick import AnalysisConfigInDesignpick
from ..types import UNSET, Unset

T = TypeVar("T", bound="AnalysisConfigIn")


@_attrs_define
class AnalysisConfigIn:
    """How the analysis tabs read a design model on an input: its designs combined by each metric's `designReduce`
    (as the leaderboard does), its best design, or every design.

        Attributes:
            design_pick (AnalysisConfigInDesignpick | Unset):  Default: AnalysisConfigInDesignpick.REDUCE.
    """

    design_pick: AnalysisConfigInDesignpick | Unset = AnalysisConfigInDesignpick.REDUCE

    def to_dict(self) -> dict[str, Any]:
        design_pick: str | Unset = UNSET
        if not isinstance(self.design_pick, Unset):
            design_pick = self.design_pick.value

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if design_pick is not UNSET:
            field_dict["designPick"] = design_pick

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _design_pick = d.pop("designPick", UNSET)
        design_pick: AnalysisConfigInDesignpick | Unset
        if isinstance(_design_pick, Unset):
            design_pick = UNSET
        else:
            design_pick = AnalysisConfigInDesignpick(_design_pick)

        analysis_config_in = cls(
            design_pick=design_pick,
        )

        return analysis_config_in
