from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.benchmark_status_cells import BenchmarkStatusCells
    from ..models.benchmark_status_num_inputs import BenchmarkStatusNumInputs
    from ..models.benchmark_status_pending_estimate_type_0 import (
        BenchmarkStatusPendingEstimateType0,
    )


T = TypeVar("T", bound="BenchmarkStatus")


@_attrs_define
class BenchmarkStatus:
    """
    Attributes:
        cells (BenchmarkStatusCells | Unset):
        num_inputs (BenchmarkStatusNumInputs | Unset): The dataset's input molecules, and how many no run has started
            yet.
        pending_estimate (BenchmarkStatusPendingEstimateType0 | None | Unset):
        spent_weighted_hours (float | Unset):
        state (str | Unset):
    """

    cells: BenchmarkStatusCells | Unset = UNSET
    num_inputs: BenchmarkStatusNumInputs | Unset = UNSET
    pending_estimate: BenchmarkStatusPendingEstimateType0 | None | Unset = UNSET
    spent_weighted_hours: float | Unset = UNSET
    state: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.benchmark_status_pending_estimate_type_0 import (
            BenchmarkStatusPendingEstimateType0,
        )

        cells: dict[str, Any] | Unset = UNSET
        if not isinstance(self.cells, Unset):
            cells = self.cells.to_dict()

        num_inputs: dict[str, Any] | Unset = UNSET
        if not isinstance(self.num_inputs, Unset):
            num_inputs = self.num_inputs.to_dict()

        pending_estimate: dict[str, Any] | None | Unset
        if isinstance(self.pending_estimate, Unset):
            pending_estimate = UNSET
        elif isinstance(self.pending_estimate, BenchmarkStatusPendingEstimateType0):
            pending_estimate = self.pending_estimate.to_dict()
        else:
            pending_estimate = self.pending_estimate

        spent_weighted_hours = self.spent_weighted_hours

        state = self.state

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if cells is not UNSET:
            field_dict["cells"] = cells
        if num_inputs is not UNSET:
            field_dict["numInputs"] = num_inputs
        if pending_estimate is not UNSET:
            field_dict["pendingEstimate"] = pending_estimate
        if spent_weighted_hours is not UNSET:
            field_dict["spentWeightedHours"] = spent_weighted_hours
        if state is not UNSET:
            field_dict["state"] = state

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_status_cells import BenchmarkStatusCells
        from ..models.benchmark_status_num_inputs import BenchmarkStatusNumInputs
        from ..models.benchmark_status_pending_estimate_type_0 import (
            BenchmarkStatusPendingEstimateType0,
        )

        d = dict(src_dict)
        _cells = d.pop("cells", UNSET)
        cells: BenchmarkStatusCells | Unset
        if isinstance(_cells, Unset):
            cells = UNSET
        else:
            cells = BenchmarkStatusCells.from_dict(_cells)

        _num_inputs = d.pop("numInputs", UNSET)
        num_inputs: BenchmarkStatusNumInputs | Unset
        if isinstance(_num_inputs, Unset):
            num_inputs = UNSET
        else:
            num_inputs = BenchmarkStatusNumInputs.from_dict(_num_inputs)

        def _parse_pending_estimate(
            data: object,
        ) -> BenchmarkStatusPendingEstimateType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pending_estimate_type_0 = BenchmarkStatusPendingEstimateType0.from_dict(data)

                return pending_estimate_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BenchmarkStatusPendingEstimateType0 | None | Unset, data)

        pending_estimate = _parse_pending_estimate(d.pop("pendingEstimate", UNSET))

        spent_weighted_hours = d.pop("spentWeightedHours", UNSET)

        state = d.pop("state", UNSET)

        benchmark_status = cls(
            cells=cells,
            num_inputs=num_inputs,
            pending_estimate=pending_estimate,
            spent_weighted_hours=spent_weighted_hours,
            state=state,
        )

        benchmark_status.additional_properties = d
        return benchmark_status

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
