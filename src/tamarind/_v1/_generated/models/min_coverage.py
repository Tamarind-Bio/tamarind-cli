from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="MinCoverage")


@_attrs_define
class MinCoverage:
    """
    Attributes:
        min_coverage (float):
    """

    min_coverage: float

    def to_dict(self) -> dict[str, Any]:
        min_coverage = self.min_coverage

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "minCoverage": min_coverage,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        min_coverage = d.pop("minCoverage")

        min_coverage = cls(
            min_coverage=min_coverage,
        )

        return min_coverage
