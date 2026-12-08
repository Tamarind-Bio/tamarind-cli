from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.benchmark_organization_routing_status import BenchmarkOrganizationRoutingStatus
from ..types import UNSET, Unset

T = TypeVar("T", bound="BenchmarkOrganizationRouting")


@_attrs_define
class BenchmarkOrganizationRouting:
    """Organization approval status. If absent, routing is personal only. Shared read access is still required.

    Attributes:
        changed_at (None | str | Unset):
        status (BenchmarkOrganizationRoutingStatus | Unset):
    """

    changed_at: None | str | Unset = UNSET
    status: BenchmarkOrganizationRoutingStatus | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        changed_at: None | str | Unset
        if isinstance(self.changed_at, Unset):
            changed_at = UNSET
        else:
            changed_at = self.changed_at

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if changed_at is not UNSET:
            field_dict["changedAt"] = changed_at
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_changed_at(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        changed_at = _parse_changed_at(d.pop("changedAt", UNSET))

        _status = d.pop("status", UNSET)
        status: BenchmarkOrganizationRoutingStatus | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = BenchmarkOrganizationRoutingStatus(_status)

        benchmark_organization_routing = cls(
            changed_at=changed_at,
            status=status,
        )

        benchmark_organization_routing.additional_properties = d
        return benchmark_organization_routing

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
