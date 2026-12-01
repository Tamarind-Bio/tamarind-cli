from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.webhook_send_result import WebhookSendResult


T = TypeVar("T", bound="WebhookVerification")


@_attrs_define
class WebhookVerification:
    """
    Attributes:
        result (WebhookSendResult):
        rev (None | str): The webhook's new `rev` when it was marked verified; null when it wasn't.
        verified (bool):
    """

    result: WebhookSendResult
    rev: None | str
    verified: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        result = self.result.to_dict()

        rev: None | str
        rev = self.rev

        verified = self.verified

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "result": result,
                "rev": rev,
                "verified": verified,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.webhook_send_result import WebhookSendResult

        d = dict(src_dict)
        result = WebhookSendResult.from_dict(d.pop("result"))

        def _parse_rev(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        rev = _parse_rev(d.pop("rev"))

        verified = d.pop("verified")

        webhook_verification = cls(
            result=result,
            rev=rev,
            verified=verified,
        )

        webhook_verification.additional_properties = d
        return webhook_verification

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
