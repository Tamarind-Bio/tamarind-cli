from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.benchmark_organization_routing import BenchmarkOrganizationRouting
    from ..models.benchmark_routing import BenchmarkRouting
    from ..models.benchmark_status import BenchmarkStatus


T = TypeVar("T", bound="BenchmarkDetail")


@_attrs_define
class BenchmarkDetail:
    """
    Attributes:
        id (str):
        name (str):
        auto_run (bool | Unset):
        created_at (datetime.datetime | None | Unset):
        description (None | str | Unset):
        group_id (str | Unset): The Molecules group whose molecules are its rows.
        max_compute_hours (float | None | Unset):
        organization_routing (BenchmarkOrganizationRouting | Unset): Organization approval status. If absent, routing is
            personal only. Shared read access is still required.
        owner (str | Unset): The owner's email.
        router (bool | Unset): Allow this benchmark to contribute routing evidence. False excludes it without deleting
            results or disabling ordinary benchmark runs.
        routing (BenchmarkRouting | Unset):
        status (BenchmarkStatus | Unset):
        task (None | str | Unset):
        task_label (None | str | Unset): Natural-language task this benchmark evaluates, for example predict aqueous
            solubility of small molecules. Needed for custom benchmark routing; null removes the label.
        updated_at (datetime.datetime | None | Unset):
        visibility (str | Unset):
        can_approve_organization_routing (bool | Unset): Whether this authenticated session can approve organization
            routing. API keys cannot approve.
        can_edit (bool | Unset): Whether you can change it: true for its owner.
        can_publish (bool | Unset):
        routing_configuration_hash (None | str | Unset): Settings and dataset hash for the displayed results. Refresh
            results if null or approval returns 409, then review and send it as expectedRoutingConfigurationHash.
    """

    id: str
    name: str
    auto_run: bool | Unset = UNSET
    created_at: datetime.datetime | None | Unset = UNSET
    description: None | str | Unset = UNSET
    group_id: str | Unset = UNSET
    max_compute_hours: float | None | Unset = UNSET
    organization_routing: BenchmarkOrganizationRouting | Unset = UNSET
    owner: str | Unset = UNSET
    router: bool | Unset = UNSET
    routing: BenchmarkRouting | Unset = UNSET
    status: BenchmarkStatus | Unset = UNSET
    task: None | str | Unset = UNSET
    task_label: None | str | Unset = UNSET
    updated_at: datetime.datetime | None | Unset = UNSET
    visibility: str | Unset = UNSET
    can_approve_organization_routing: bool | Unset = UNSET
    can_edit: bool | Unset = UNSET
    can_publish: bool | Unset = UNSET
    routing_configuration_hash: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        auto_run = self.auto_run

        created_at: None | str | Unset
        if isinstance(self.created_at, Unset):
            created_at = UNSET
        elif isinstance(self.created_at, datetime.datetime):
            created_at = self.created_at.isoformat()
        else:
            created_at = self.created_at

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        group_id = self.group_id

        max_compute_hours: float | None | Unset
        if isinstance(self.max_compute_hours, Unset):
            max_compute_hours = UNSET
        else:
            max_compute_hours = self.max_compute_hours

        organization_routing: dict[str, Any] | Unset = UNSET
        if not isinstance(self.organization_routing, Unset):
            organization_routing = self.organization_routing.to_dict()

        owner = self.owner

        router = self.router

        routing: dict[str, Any] | Unset = UNSET
        if not isinstance(self.routing, Unset):
            routing = self.routing.to_dict()

        status: dict[str, Any] | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.to_dict()

        task: None | str | Unset
        if isinstance(self.task, Unset):
            task = UNSET
        else:
            task = self.task

        task_label: None | str | Unset
        if isinstance(self.task_label, Unset):
            task_label = UNSET
        else:
            task_label = self.task_label

        updated_at: None | str | Unset
        if isinstance(self.updated_at, Unset):
            updated_at = UNSET
        elif isinstance(self.updated_at, datetime.datetime):
            updated_at = self.updated_at.isoformat()
        else:
            updated_at = self.updated_at

        visibility = self.visibility

        can_approve_organization_routing = self.can_approve_organization_routing

        can_edit = self.can_edit

        can_publish = self.can_publish

        routing_configuration_hash: None | str | Unset
        if isinstance(self.routing_configuration_hash, Unset):
            routing_configuration_hash = UNSET
        else:
            routing_configuration_hash = self.routing_configuration_hash

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
            }
        )
        if auto_run is not UNSET:
            field_dict["autoRun"] = auto_run
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if description is not UNSET:
            field_dict["description"] = description
        if group_id is not UNSET:
            field_dict["groupId"] = group_id
        if max_compute_hours is not UNSET:
            field_dict["maxComputeHours"] = max_compute_hours
        if organization_routing is not UNSET:
            field_dict["organizationRouting"] = organization_routing
        if owner is not UNSET:
            field_dict["owner"] = owner
        if router is not UNSET:
            field_dict["router"] = router
        if routing is not UNSET:
            field_dict["routing"] = routing
        if status is not UNSET:
            field_dict["status"] = status
        if task is not UNSET:
            field_dict["task"] = task
        if task_label is not UNSET:
            field_dict["taskLabel"] = task_label
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at
        if visibility is not UNSET:
            field_dict["visibility"] = visibility
        if can_approve_organization_routing is not UNSET:
            field_dict["canApproveOrganizationRouting"] = can_approve_organization_routing
        if can_edit is not UNSET:
            field_dict["canEdit"] = can_edit
        if can_publish is not UNSET:
            field_dict["canPublish"] = can_publish
        if routing_configuration_hash is not UNSET:
            field_dict["routingConfigurationHash"] = routing_configuration_hash

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_organization_routing import BenchmarkOrganizationRouting
        from ..models.benchmark_routing import BenchmarkRouting
        from ..models.benchmark_status import BenchmarkStatus

        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        auto_run = d.pop("autoRun", UNSET)

        def _parse_created_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_at_type_0 = isoparse(data)

                return created_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        created_at = _parse_created_at(d.pop("createdAt", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        group_id = d.pop("groupId", UNSET)

        def _parse_max_compute_hours(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        max_compute_hours = _parse_max_compute_hours(d.pop("maxComputeHours", UNSET))

        _organization_routing = d.pop("organizationRouting", UNSET)
        organization_routing: BenchmarkOrganizationRouting | Unset
        if isinstance(_organization_routing, Unset):
            organization_routing = UNSET
        else:
            organization_routing = BenchmarkOrganizationRouting.from_dict(_organization_routing)

        owner = d.pop("owner", UNSET)

        router = d.pop("router", UNSET)

        _routing = d.pop("routing", UNSET)
        routing: BenchmarkRouting | Unset
        if isinstance(_routing, Unset):
            routing = UNSET
        else:
            routing = BenchmarkRouting.from_dict(_routing)

        _status = d.pop("status", UNSET)
        status: BenchmarkStatus | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = BenchmarkStatus.from_dict(_status)

        def _parse_task(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task = _parse_task(d.pop("task", UNSET))

        def _parse_task_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task_label = _parse_task_label(d.pop("taskLabel", UNSET))

        def _parse_updated_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                updated_at_type_0 = isoparse(data)

                return updated_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        updated_at = _parse_updated_at(d.pop("updatedAt", UNSET))

        visibility = d.pop("visibility", UNSET)

        can_approve_organization_routing = d.pop("canApproveOrganizationRouting", UNSET)

        can_edit = d.pop("canEdit", UNSET)

        can_publish = d.pop("canPublish", UNSET)

        def _parse_routing_configuration_hash(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        routing_configuration_hash = _parse_routing_configuration_hash(
            d.pop("routingConfigurationHash", UNSET)
        )

        benchmark_detail = cls(
            id=id,
            name=name,
            auto_run=auto_run,
            created_at=created_at,
            description=description,
            group_id=group_id,
            max_compute_hours=max_compute_hours,
            organization_routing=organization_routing,
            owner=owner,
            router=router,
            routing=routing,
            status=status,
            task=task,
            task_label=task_label,
            updated_at=updated_at,
            visibility=visibility,
            can_approve_organization_routing=can_approve_organization_routing,
            can_edit=can_edit,
            can_publish=can_publish,
            routing_configuration_hash=routing_configuration_hash,
        )

        benchmark_detail.additional_properties = d
        return benchmark_detail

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
