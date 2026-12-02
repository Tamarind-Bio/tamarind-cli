from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.set_webhook_request_events_item import SetWebhookRequestEventsItem
from ..types import UNSET, Unset

T = TypeVar("T", bound="SetWebhookRequest")


@_attrs_define
class SetWebhookRequest:
    """
    Attributes:
        events (list[SetWebhookRequestEventsItem]):
        url (str): An https URL on a public address.
        enabled (bool | Unset):  Default: True.
        expected_rev (str | Unset): The `rev` you read. Empty means the webhook must not exist yet. Omit it to replace
            whatever is there (409 only if another save lands at the same moment).
        secret (str | Unset): Your own signing secret, any non-empty text. Omit it to have one generated on the first
            save and kept after.
        tools (list[str] | Unset): Tool names whose jobs and batches send events. Empty (the default) means every tool.
    """

    events: list[SetWebhookRequestEventsItem]
    url: str
    enabled: bool | Unset = True
    expected_rev: str | Unset = UNSET
    secret: str | Unset = UNSET
    tools: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        events = []
        for events_item_data in self.events:
            events_item = events_item_data.value
            events.append(events_item)

        url = self.url

        enabled = self.enabled

        expected_rev = self.expected_rev

        secret = self.secret

        tools: list[str] | Unset = UNSET
        if not isinstance(self.tools, Unset):
            tools = self.tools

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "events": events,
                "url": url,
            }
        )
        if enabled is not UNSET:
            field_dict["enabled"] = enabled
        if expected_rev is not UNSET:
            field_dict["expectedRev"] = expected_rev
        if secret is not UNSET:
            field_dict["secret"] = secret
        if tools is not UNSET:
            field_dict["tools"] = tools

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        events = []
        _events = d.pop("events")
        for events_item_data in _events:
            events_item = SetWebhookRequestEventsItem(events_item_data)

            events.append(events_item)

        url = d.pop("url")

        enabled = d.pop("enabled", UNSET)

        expected_rev = d.pop("expectedRev", UNSET)

        secret = d.pop("secret", UNSET)

        tools = cast(list[str], d.pop("tools", UNSET))

        set_webhook_request = cls(
            events=events,
            url=url,
            enabled=enabled,
            expected_rev=expected_rev,
            secret=secret,
            tools=tools,
        )

        return set_webhook_request
