from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.benchmark_launch import BenchmarkLaunch


T = TypeVar("T", bound="BenchmarkRunLaunch")


@_attrs_define
class BenchmarkRunLaunch:
    """
    Attributes:
        launch (BenchmarkLaunch | None):
    """

    launch: BenchmarkLaunch | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.benchmark_launch import BenchmarkLaunch

        launch: dict[str, Any] | None
        if isinstance(self.launch, BenchmarkLaunch):
            launch = self.launch.to_dict()
        else:
            launch = self.launch

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "launch": launch,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_launch import BenchmarkLaunch

        d = dict(src_dict)

        def _parse_launch(data: object) -> BenchmarkLaunch | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                launch_type_0 = BenchmarkLaunch.from_dict(data)

                return launch_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BenchmarkLaunch | None, data)

        launch = _parse_launch(d.pop("launch"))

        benchmark_run_launch = cls(
            launch=launch,
        )

        benchmark_run_launch.additional_properties = d
        return benchmark_run_launch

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
