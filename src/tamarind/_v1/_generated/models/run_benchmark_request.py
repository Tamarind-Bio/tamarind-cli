from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="RunBenchmarkRequest")


@_attrs_define
class RunBenchmarkRequest:
    """
    Attributes:
        rerun (bool | Unset):  Default: False.
        retry (bool | Unset):  Default: False.
    """

    rerun: bool | Unset = False
    retry: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        rerun = self.rerun

        retry = self.retry

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if rerun is not UNSET:
            field_dict["rerun"] = rerun
        if retry is not UNSET:
            field_dict["retry"] = retry

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        rerun = d.pop("rerun", UNSET)

        retry = d.pop("retry", UNSET)

        run_benchmark_request = cls(
            rerun=rerun,
            retry=retry,
        )

        return run_benchmark_request
