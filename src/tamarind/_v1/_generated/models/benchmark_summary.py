from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.benchmark_summary_evaluator_tools_item import BenchmarkSummaryEvaluatorToolsItem
    from ..models.benchmark_summary_model_tools_item import BenchmarkSummaryModelToolsItem


T = TypeVar("T", bound="BenchmarkSummary")


@_attrs_define
class BenchmarkSummary:
    """A benchmark as a list shows it.

    Attributes:
        id (str):
        name (str):
        author (str | Unset):
        created_at (datetime.datetime | None | Unset):
        description (None | str | Unset):
        evaluator_tools (list[BenchmarkSummaryEvaluatorToolsItem] | Unset):
        evaluators (list[str] | Unset): Evaluator keys.
        group_id (str | Unset):
        last_run_at (None | str | Unset):
        mine (bool | Unset):
        model_tools (list[BenchmarkSummaryModelToolsItem] | Unset):
        models (list[str] | Unset): Model keys.
        owner (str | Unset):
        status (str | Unset):
        task (None | str | Unset):
        updated_at (datetime.datetime | None | Unset):
        visibility (str | Unset):
    """

    id: str
    name: str
    author: str | Unset = UNSET
    created_at: datetime.datetime | None | Unset = UNSET
    description: None | str | Unset = UNSET
    evaluator_tools: list[BenchmarkSummaryEvaluatorToolsItem] | Unset = UNSET
    evaluators: list[str] | Unset = UNSET
    group_id: str | Unset = UNSET
    last_run_at: None | str | Unset = UNSET
    mine: bool | Unset = UNSET
    model_tools: list[BenchmarkSummaryModelToolsItem] | Unset = UNSET
    models: list[str] | Unset = UNSET
    owner: str | Unset = UNSET
    status: str | Unset = UNSET
    task: None | str | Unset = UNSET
    updated_at: datetime.datetime | None | Unset = UNSET
    visibility: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        author = self.author

        created_at: None | str | Unset
        if isinstance(self.created_at, Unset):
            created_at = UNSET
        elif isinstance(self.created_at, datetime.datetime):
            created_at = self.created_at.isoformat()
        else:
            created_at = self.created_at

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        evaluator_tools: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.evaluator_tools, Unset):
            evaluator_tools = []
            for evaluator_tools_item_data in self.evaluator_tools:
                evaluator_tools_item = evaluator_tools_item_data.to_dict()
                evaluator_tools.append(evaluator_tools_item)

        evaluators: list[str] | Unset = UNSET
        if not isinstance(self.evaluators, Unset):
            evaluators = self.evaluators

        group_id = self.group_id

        last_run_at: None | str | Unset
        if isinstance(self.last_run_at, Unset):
            last_run_at = UNSET
        else:
            last_run_at = self.last_run_at

        mine = self.mine

        model_tools: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.model_tools, Unset):
            model_tools = []
            for model_tools_item_data in self.model_tools:
                model_tools_item = model_tools_item_data.to_dict()
                model_tools.append(model_tools_item)

        models: list[str] | Unset = UNSET
        if not isinstance(self.models, Unset):
            models = self.models

        owner = self.owner

        status = self.status

        task: None | str | Unset
        if isinstance(self.task, Unset):
            task = UNSET
        else:
            task = self.task

        updated_at: None | str | Unset
        if isinstance(self.updated_at, Unset):
            updated_at = UNSET
        elif isinstance(self.updated_at, datetime.datetime):
            updated_at = self.updated_at.isoformat()
        else:
            updated_at = self.updated_at

        visibility = self.visibility

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
            }
        )
        if author is not UNSET:
            field_dict["author"] = author
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if description is not UNSET:
            field_dict["description"] = description
        if evaluator_tools is not UNSET:
            field_dict["evaluatorTools"] = evaluator_tools
        if evaluators is not UNSET:
            field_dict["evaluators"] = evaluators
        if group_id is not UNSET:
            field_dict["groupId"] = group_id
        if last_run_at is not UNSET:
            field_dict["lastRunAt"] = last_run_at
        if mine is not UNSET:
            field_dict["mine"] = mine
        if model_tools is not UNSET:
            field_dict["modelTools"] = model_tools
        if models is not UNSET:
            field_dict["models"] = models
        if owner is not UNSET:
            field_dict["owner"] = owner
        if status is not UNSET:
            field_dict["status"] = status
        if task is not UNSET:
            field_dict["task"] = task
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at
        if visibility is not UNSET:
            field_dict["visibility"] = visibility

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.benchmark_summary_evaluator_tools_item import (
            BenchmarkSummaryEvaluatorToolsItem,
        )
        from ..models.benchmark_summary_model_tools_item import BenchmarkSummaryModelToolsItem

        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        author = d.pop("author", UNSET)

        def _parse_created_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                created_at_type_0 = isoparse(data)

                return created_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        created_at = _parse_created_at(d.pop("createdAt", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        _evaluator_tools = d.pop("evaluatorTools", UNSET)
        evaluator_tools: list[BenchmarkSummaryEvaluatorToolsItem] | Unset = UNSET
        if _evaluator_tools is not UNSET:
            evaluator_tools = []
            for evaluator_tools_item_data in _evaluator_tools:
                evaluator_tools_item = BenchmarkSummaryEvaluatorToolsItem.from_dict(
                    evaluator_tools_item_data
                )

                evaluator_tools.append(evaluator_tools_item)

        evaluators = cast(list[str], d.pop("evaluators", UNSET))

        group_id = d.pop("groupId", UNSET)

        def _parse_last_run_at(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        last_run_at = _parse_last_run_at(d.pop("lastRunAt", UNSET))

        mine = d.pop("mine", UNSET)

        _model_tools = d.pop("modelTools", UNSET)
        model_tools: list[BenchmarkSummaryModelToolsItem] | Unset = UNSET
        if _model_tools is not UNSET:
            model_tools = []
            for model_tools_item_data in _model_tools:
                model_tools_item = BenchmarkSummaryModelToolsItem.from_dict(model_tools_item_data)

                model_tools.append(model_tools_item)

        models = cast(list[str], d.pop("models", UNSET))

        owner = d.pop("owner", UNSET)

        status = d.pop("status", UNSET)

        def _parse_task(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task = _parse_task(d.pop("task", UNSET))

        def _parse_updated_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                updated_at_type_0 = isoparse(data)

                return updated_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        updated_at = _parse_updated_at(d.pop("updatedAt", UNSET))

        visibility = d.pop("visibility", UNSET)

        benchmark_summary = cls(
            id=id,
            name=name,
            author=author,
            created_at=created_at,
            description=description,
            evaluator_tools=evaluator_tools,
            evaluators=evaluators,
            group_id=group_id,
            last_run_at=last_run_at,
            mine=mine,
            model_tools=model_tools,
            models=models,
            owner=owner,
            status=status,
            task=task,
            updated_at=updated_at,
            visibility=visibility,
        )

        benchmark_summary.additional_properties = d
        return benchmark_summary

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
