from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="WebhookSendResult")


@_attrs_define
class WebhookSendResult:
    """
    Attributes:
        error (None | str): Why it failed, in a few words; null when it worked.
        http_code (int | None): The endpoint's status code; null when it never answered.
        latency_ms (int):
        ok (bool): The endpoint answered 2xx.
    """

    error: None | str
    http_code: int | None
    latency_ms: int
    ok: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error: None | str
        error = self.error

        http_code: int | None
        http_code = self.http_code

        latency_ms = self.latency_ms

        ok = self.ok

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
                "httpCode": http_code,
                "latencyMs": latency_ms,
                "ok": ok,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_error(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        error = _parse_error(d.pop("error"))

        def _parse_http_code(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        http_code = _parse_http_code(d.pop("httpCode"))

        latency_ms = d.pop("latencyMs")

        ok = d.pop("ok")

        webhook_send_result = cls(
            error=error,
            http_code=http_code,
            latency_ms=latency_ms,
            ok=ok,
        )

        webhook_send_result.additional_properties = d
        return webhook_send_result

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
