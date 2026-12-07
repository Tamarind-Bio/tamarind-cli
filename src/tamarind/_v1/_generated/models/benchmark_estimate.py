from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="BenchmarkEstimate")


@_attrs_define
class BenchmarkEstimate:
    """What a launch would cost.

    Attributes:
        compute_hours (float):
        jobs (int):
        notes (list[str]):
        cells (int | Unset): On `estimateBenchmark`: the results the run would compute.
    """

    compute_hours: float
    jobs: int
    notes: list[str]
    cells: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        compute_hours = self.compute_hours

        jobs = self.jobs

        notes = self.notes

        cells = self.cells

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "computeHours": compute_hours,
                "jobs": jobs,
                "notes": notes,
            }
        )
        if cells is not UNSET:
            field_dict["cells"] = cells

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        compute_hours = d.pop("computeHours")

        jobs = d.pop("jobs")

        notes = cast(list[str], d.pop("notes"))

        cells = d.pop("cells", UNSET)

        benchmark_estimate = cls(
            compute_hours=compute_hours,
            jobs=jobs,
            notes=notes,
            cells=cells,
        )

        benchmark_estimate.additional_properties = d
        return benchmark_estimate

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
