from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.benchmark_estimate import BenchmarkEstimate
    from ..models.benchmark_finding import BenchmarkFinding
    from ..models.benchmark_validation_definition import BenchmarkValidationDefinition


T = TypeVar("T", bound="BenchmarkValidation")


@_attrs_define
class BenchmarkValidation:
    """A dry run: the definition as it would be saved, and what is wrong with it.

    Attributes:
        definition (BenchmarkValidationDefinition):
        estimate (BenchmarkEstimate | None):
        problems (list[BenchmarkFinding]):
        valid (bool):
        warnings (list[BenchmarkFinding]):
    """

    definition: BenchmarkValidationDefinition
    estimate: BenchmarkEstimate | None
    problems: list[BenchmarkFinding]
    valid: bool
    warnings: list[BenchmarkFinding]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.benchmark_estimate import BenchmarkEstimate

        definition = self.definition.to_dict()

        estimate: dict[str, Any] | None
        if isinstance(self.estimate, BenchmarkEstimate):
            estimate = self.estimate.to_dict()
        else:
            estimate = self.estimate

        problems = []
        for problems_item_data in self.problems:
            problems_item = problems_item_data.to_dict()
            problems.append(problems_item)

        valid = self.valid

        warnings = []
        for warnings_item_data in self.warnings:
            warnings_item = warnings_item_data.to_dict()
            warnings.append(warnings_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "definition": definition,
                "estimate": estimate,
                "problems": problems,
                "valid": valid,
                "warnings": warnings,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_estimate import BenchmarkEstimate
        from ..models.benchmark_finding import BenchmarkFinding
        from ..models.benchmark_validation_definition import BenchmarkValidationDefinition

        d = dict(src_dict)
        definition = BenchmarkValidationDefinition.from_dict(d.pop("definition"))

        def _parse_estimate(data: object) -> BenchmarkEstimate | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                estimate_type_0 = BenchmarkEstimate.from_dict(data)

                return estimate_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BenchmarkEstimate | None, data)

        estimate = _parse_estimate(d.pop("estimate"))

        problems = []
        _problems = d.pop("problems")
        for problems_item_data in _problems:
            problems_item = BenchmarkFinding.from_dict(problems_item_data)

            problems.append(problems_item)

        valid = d.pop("valid")

        warnings = []
        _warnings = d.pop("warnings")
        for warnings_item_data in _warnings:
            warnings_item = BenchmarkFinding.from_dict(warnings_item_data)

            warnings.append(warnings_item)

        benchmark_validation = cls(
            definition=definition,
            estimate=estimate,
            problems=problems,
            valid=valid,
            warnings=warnings,
        )

        benchmark_validation.additional_properties = d
        return benchmark_validation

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
