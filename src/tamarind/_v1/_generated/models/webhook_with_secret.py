from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.webhook_with_secret_events_item import WebhookWithSecretEventsItem

T = TypeVar("T", bound="WebhookWithSecret")


@_attrs_define
class WebhookWithSecret:
    """
    Attributes:
        created_at (datetime.datetime | None):
        enabled (bool): Events go out only while both `enabled` and `verified` are true.
        events (list[WebhookWithSecretEventsItem]):
        last_rotated_at (datetime.datetime | None): When the secret was last rotated; null if never.
        rev (str): The revision, new on every change. Send it as `expectedRev` so a change made since you read it isn't
            overwritten.
        schema_version (str): The `SchemaVersion` of the payloads sent, `2026-08`.
        secret (None | str): The signing secret, returned only by the save that generated it and by a rotation; null
            otherwise. It's never shown again.
        secret_hint (str): The start and end of the signing secret, to tell secrets apart.
        tools (list[str]): Tool names whose jobs and batches send events. Empty means every tool. Not checked against
            the catalog.
        updated_at (datetime.datetime | None):
        url (str): Where events are POSTed.
        verified (bool): The endpoint answered the verification ping (`verifyWebhook`) with a 2xx since its URL or
            secret last changed.
    """

    created_at: datetime.datetime | None
    enabled: bool
    events: list[WebhookWithSecretEventsItem]
    last_rotated_at: datetime.datetime | None
    rev: str
    schema_version: str
    secret: None | str
    secret_hint: str
    tools: list[str]
    updated_at: datetime.datetime | None
    url: str
    verified: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at: None | str
        if isinstance(self.created_at, datetime.datetime):
            created_at = self.created_at.isoformat()
        else:
            created_at = self.created_at

        enabled = self.enabled

        events = []
        for events_item_data in self.events:
            events_item = events_item_data.value
            events.append(events_item)

        last_rotated_at: None | str
        if isinstance(self.last_rotated_at, datetime.datetime):
            last_rotated_at = self.last_rotated_at.isoformat()
        else:
            last_rotated_at = self.last_rotated_at

        rev = self.rev

        schema_version = self.schema_version

        secret: None | str
        secret = self.secret

        secret_hint = self.secret_hint

        tools = self.tools

        updated_at: None | str
        if isinstance(self.updated_at, datetime.datetime):
            updated_at = self.updated_at.isoformat()
        else:
            updated_at = self.updated_at

        url = self.url

        verified = self.verified

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "createdAt": created_at,
                "enabled": enabled,
                "events": events,
                "lastRotatedAt": last_rotated_at,
                "rev": rev,
                "schemaVersion": schema_version,
                "secret": secret,
                "secretHint": secret_hint,
                "tools": tools,
                "updatedAt": updated_at,
                "url": url,
                "verified": verified,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_created_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_at_type_0 = isoparse(data)

                return created_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        created_at = _parse_created_at(d.pop("createdAt"))

        enabled = d.pop("enabled")

        events = []
        _events = d.pop("events")
        for events_item_data in _events:
            events_item = WebhookWithSecretEventsItem(events_item_data)

            events.append(events_item)

        def _parse_last_rotated_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                last_rotated_at_type_0 = isoparse(data)

                return last_rotated_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        last_rotated_at = _parse_last_rotated_at(d.pop("lastRotatedAt"))

        rev = d.pop("rev")

        schema_version = d.pop("schemaVersion")

        def _parse_secret(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        secret = _parse_secret(d.pop("secret"))

        secret_hint = d.pop("secretHint")

        tools = cast(list[str], d.pop("tools"))

        def _parse_updated_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                updated_at_type_0 = isoparse(data)

                return updated_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        updated_at = _parse_updated_at(d.pop("updatedAt"))

        url = d.pop("url")

        verified = d.pop("verified")

        webhook_with_secret = cls(
            created_at=created_at,
            enabled=enabled,
            events=events,
            last_rotated_at=last_rotated_at,
            rev=rev,
            schema_version=schema_version,
            secret=secret,
            secret_hint=secret_hint,
            tools=tools,
            updated_at=updated_at,
            url=url,
            verified=verified,
        )

        webhook_with_secret.additional_properties = d
        return webhook_with_secret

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
