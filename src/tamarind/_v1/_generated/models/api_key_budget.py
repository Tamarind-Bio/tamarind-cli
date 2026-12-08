from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.api_key_budget_period import ApiKeyBudgetPeriod

T = TypeVar("T", bound="ApiKeyBudget")


@_attrs_define
class ApiKeyBudget:
    """A hard spending limit on a key. Not supported yet; the shape is kept for when key budgets are enforced.

    Attributes:
        compute_hours (float):
        period (ApiKeyBudgetPeriod):
    """

    compute_hours: float
    period: ApiKeyBudgetPeriod

    def to_dict(self) -> dict[str, Any]:
        compute_hours = self.compute_hours

        period = self.period.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "computeHours": compute_hours,
                "period": period,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        compute_hours = d.pop("computeHours")

        period = ApiKeyBudgetPeriod(d.pop("period"))

        api_key_budget = cls(
            compute_hours=compute_hours,
            period=period,
        )

        return api_key_budget
