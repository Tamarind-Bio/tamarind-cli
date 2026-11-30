from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="RemoveKeys")


@_attrs_define
class RemoveKeys:
    """
    Attributes:
        evaluators (list[str] | Unset):
        metrics (list[str] | Unset):
        models (list[str] | Unset):
        subtasks (list[str] | Unset):
    """

    evaluators: list[str] | Unset = UNSET
    metrics: list[str] | Unset = UNSET
    models: list[str] | Unset = UNSET
    subtasks: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        evaluators: list[str] | Unset = UNSET
        if not isinstance(self.evaluators, Unset):
            evaluators = self.evaluators

        metrics: list[str] | Unset = UNSET
        if not isinstance(self.metrics, Unset):
            metrics = self.metrics

        models: list[str] | Unset = UNSET
        if not isinstance(self.models, Unset):
            models = self.models

        subtasks: list[str] | Unset = UNSET
        if not isinstance(self.subtasks, Unset):
            subtasks = self.subtasks

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if evaluators is not UNSET:
            field_dict["evaluators"] = evaluators
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if models is not UNSET:
            field_dict["models"] = models
        if subtasks is not UNSET:
            field_dict["subtasks"] = subtasks

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        evaluators = cast(list[str], d.pop("evaluators", UNSET))

        metrics = cast(list[str], d.pop("metrics", UNSET))

        models = cast(list[str], d.pop("models", UNSET))

        subtasks = cast(list[str], d.pop("subtasks", UNSET))

        remove_keys = cls(
            evaluators=evaluators,
            metrics=metrics,
            models=models,
            subtasks=subtasks,
        )

        return remove_keys
