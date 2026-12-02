from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.webhook_delivery_attempt import WebhookDeliveryAttempt


T = TypeVar("T", bound="WebhookDelivery")


@_attrs_define
class WebhookDelivery:
    """
    Attributes:
        attempts (list[WebhookDeliveryAttempt]):
        delivery_id (str): The payload's `DeliveryId`. Retries keep it, so use it to drop duplicates.
        event (str):
        is_test (bool): Sent by `sendWebhookTest`.
        job_name (str): The job, batch or pipeline run's name (its id when it has none).
        occurred_at (str):
        status (str): `pending`, `retrying`, `delivered`, `failed` or `canceled`.
    """

    attempts: list[WebhookDeliveryAttempt]
    delivery_id: str
    event: str
    is_test: bool
    job_name: str
    occurred_at: str
    status: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        attempts = []
        for attempts_item_data in self.attempts:
            attempts_item = attempts_item_data.to_dict()
            attempts.append(attempts_item)

        delivery_id = self.delivery_id

        event = self.event

        is_test = self.is_test

        job_name = self.job_name

        occurred_at = self.occurred_at

        status = self.status

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "attempts": attempts,
                "deliveryId": delivery_id,
                "event": event,
                "isTest": is_test,
                "jobName": job_name,
                "occurredAt": occurred_at,
                "status": status,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.webhook_delivery_attempt import WebhookDeliveryAttempt

        d = dict(src_dict)
        attempts = []
        _attempts = d.pop("attempts")
        for attempts_item_data in _attempts:
            attempts_item = WebhookDeliveryAttempt.from_dict(attempts_item_data)

            attempts.append(attempts_item)

        delivery_id = d.pop("deliveryId")

        event = d.pop("event")

        is_test = d.pop("isTest")

        job_name = d.pop("jobName")

        occurred_at = d.pop("occurredAt")

        status = d.pop("status")

        webhook_delivery = cls(
            attempts=attempts,
            delivery_id=delivery_id,
            event=event,
            is_test=is_test,
            job_name=job_name,
            occurred_at=occurred_at,
            status=status,
        )

        webhook_delivery.additional_properties = d
        return webhook_delivery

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
