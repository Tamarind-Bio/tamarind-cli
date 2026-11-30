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
        jobs (int):
        notes (list[str]):
        weighted_hours (float):
        cells (int | Unset): On `estimateBenchmark`: the results the run would compute.
    """

    jobs: int
    notes: list[str]
    weighted_hours: float
    cells: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        jobs = self.jobs

        notes = self.notes

        weighted_hours = self.weighted_hours

        cells = self.cells

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "jobs": jobs,
                "notes": notes,
                "weightedHours": weighted_hours,
            }
        )
        if cells is not UNSET:
            field_dict["cells"] = cells

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        jobs = d.pop("jobs")

        notes = cast(list[str], d.pop("notes"))

        weighted_hours = d.pop("weightedHours")

        cells = d.pop("cells", UNSET)

        benchmark_estimate = cls(
            jobs=jobs,
            notes=notes,
            weighted_hours=weighted_hours,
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
