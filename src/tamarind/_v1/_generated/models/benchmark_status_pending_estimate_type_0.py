from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="BenchmarkStatusPendingEstimateType0")


@_attrs_define
class BenchmarkStatusPendingEstimateType0:
    """
    Attributes:
        compute_hours (float | Unset):
    """

    compute_hours: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        compute_hours = self.compute_hours

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if compute_hours is not UNSET:
            field_dict["computeHours"] = compute_hours

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        compute_hours = d.pop("computeHours", UNSET)

        benchmark_status_pending_estimate_type_0 = cls(
            compute_hours=compute_hours,
        )

        benchmark_status_pending_estimate_type_0.additional_properties = d
        return benchmark_status_pending_estimate_type_0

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
