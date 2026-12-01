from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="WebhookRevisionRequest")


@_attrs_define
class WebhookRevisionRequest:
    """
    Attributes:
        expected_rev (str | Unset): The `rev` you read. An empty one is refused (422), not taken as omitted.
    """

    expected_rev: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        expected_rev = self.expected_rev

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if expected_rev is not UNSET:
            field_dict["expectedRev"] = expected_rev

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        expected_rev = d.pop("expectedRev", UNSET)

        webhook_revision_request = cls(
            expected_rev=expected_rev,
        )

        return webhook_revision_request
