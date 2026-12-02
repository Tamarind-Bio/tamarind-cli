from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.webhook_test_request_kind import WebhookTestRequestKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="WebhookTestRequest")


@_attrs_define
class WebhookTestRequest:
    """
    Attributes:
        expected_rev (str | Unset): The `rev` you read. An empty one is refused (422), not taken as omitted.
        kind (WebhookTestRequestKind | Unset): The sample to send: `job.completed`, `batch.completed` or
            `pipeline.run.completed`. Default: WebhookTestRequestKind.JOB.
    """

    expected_rev: str | Unset = UNSET
    kind: WebhookTestRequestKind | Unset = WebhookTestRequestKind.JOB

    def to_dict(self) -> dict[str, Any]:
        expected_rev = self.expected_rev

        kind: str | Unset = UNSET
        if not isinstance(self.kind, Unset):
            kind = self.kind.value

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if expected_rev is not UNSET:
            field_dict["expectedRev"] = expected_rev
        if kind is not UNSET:
            field_dict["kind"] = kind

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        expected_rev = d.pop("expectedRev", UNSET)

        _kind = d.pop("kind", UNSET)
        kind: WebhookTestRequestKind | Unset
        if isinstance(_kind, Unset):
            kind = UNSET
        else:
            kind = WebhookTestRequestKind(_kind)

        webhook_test_request = cls(
            expected_rev=expected_rev,
            kind=kind,
        )

        return webhook_test_request
