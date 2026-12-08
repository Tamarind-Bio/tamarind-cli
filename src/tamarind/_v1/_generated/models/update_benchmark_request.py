from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.update_benchmark_request_organization_routing import (
    UpdateBenchmarkRequestOrganizationRouting,
)
from ..models.update_benchmark_request_task_type_0 import UpdateBenchmarkRequestTaskType0
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.evaluator_spec_in import EvaluatorSpecIn
    from ..models.metric_spec_in import MetricSpecIn
    from ..models.model_spec_in import ModelSpecIn
    from ..models.remove_keys import RemoveKeys
    from ..models.results_config_in import ResultsConfigIn
    from ..models.subtask_in import SubtaskIn
    from ..models.update_benchmark_request_routing import UpdateBenchmarkRequestRouting


T = TypeVar("T", bound="UpdateBenchmarkRequest")


@_attrs_define
class UpdateBenchmarkRequest:
    """Fields left out are unchanged. `models`/`evaluators`/`metrics` upsert by key; removal is `remove` only. Routing
    setup is validated here, not in recommendation responses. Set taskLabel, router, and routing.primaryMetric together
    when needed. Unrelated edits to older incomplete benchmarks remain allowed. Routing metadata changes do not launch
    compute. Setup warnings and routingResolution explain incomplete input bindings; eligibility does not guarantee
    attributable scores for a particular model version.

        Attributes:
            benchmark_id (str):
            author (None | str | Unset):
            auto_run (bool | None | Unset):
            citation (None | str | Unset):
            description (None | str | Unset):
            evaluators (list[EvaluatorSpecIn] | None | Unset):
            expected_routing_configuration_hash (str | Unset): Required with organizationRouting=enable; copy
                routingConfigurationHash from the benchmark detail just reviewed.
            max_compute_hours (float | None | Unset):
            methods (None | str | Unset):
            metrics (list[MetricSpecIn] | None | Unset):
            models (list[ModelSpecIn] | None | Unset):
            name (None | str | Unset):
            organization_routing (UpdateBenchmarkRequestOrganizationRouting | Unset): Separate action. Creator requests
                approval; an organization admin enables use for teammates using the reviewed expectedRoutingConfigurationHash. A
                changed or missing hash returns 409. Approval enables a live benchmark source; scores may update and evidence
                revalidates current scores and job provenance on each request. It does not freeze reviewed result values.
                Existing sharing permissions apply. API keys cannot approve.
            remove (RemoveKeys | Unset):
            results_config (None | ResultsConfigIn | Unset):
            router (bool | Unset): Allow the router to consider this benchmark. Explicit routing setup requires a taskLabel
                and a ranked primary outcome. Set false to opt out.
            routing (UpdateBenchmarkRequestRouting | Unset): Optional routing outcome. Inputs and matching methods are
                inferred internally.
            subtasks (list[SubtaskIn] | None | Unset):
            task (None | Unset | UpdateBenchmarkRequestTaskType0):
            task_label (None | str | Unset): Plain-language task measured by this benchmark. Empty string or null clears it
                and disables routing unless router is explicitly supplied. Enabling routing requires a non-empty label.
    """

    benchmark_id: str
    author: None | str | Unset = UNSET
    auto_run: bool | None | Unset = UNSET
    citation: None | str | Unset = UNSET
    description: None | str | Unset = UNSET
    evaluators: list[EvaluatorSpecIn] | None | Unset = UNSET
    expected_routing_configuration_hash: str | Unset = UNSET
    max_compute_hours: float | None | Unset = UNSET
    methods: None | str | Unset = UNSET
    metrics: list[MetricSpecIn] | None | Unset = UNSET
    models: list[ModelSpecIn] | None | Unset = UNSET
    name: None | str | Unset = UNSET
    organization_routing: UpdateBenchmarkRequestOrganizationRouting | Unset = UNSET
    remove: RemoveKeys | Unset = UNSET
    results_config: None | ResultsConfigIn | Unset = UNSET
    router: bool | Unset = UNSET
    routing: UpdateBenchmarkRequestRouting | Unset = UNSET
    subtasks: list[SubtaskIn] | None | Unset = UNSET
    task: None | Unset | UpdateBenchmarkRequestTaskType0 = UNSET
    task_label: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.results_config_in import ResultsConfigIn

        benchmark_id = self.benchmark_id

        author: None | str | Unset
        if isinstance(self.author, Unset):
            author = UNSET
        else:
            author = self.author

        auto_run: bool | None | Unset
        if isinstance(self.auto_run, Unset):
            auto_run = UNSET
        else:
            auto_run = self.auto_run

        citation: None | str | Unset
        if isinstance(self.citation, Unset):
            citation = UNSET
        else:
            citation = self.citation

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        evaluators: list[dict[str, Any]] | None | Unset
        if isinstance(self.evaluators, Unset):
            evaluators = UNSET
        elif isinstance(self.evaluators, list):
            evaluators = []
            for evaluators_type_0_item_data in self.evaluators:
                evaluators_type_0_item = evaluators_type_0_item_data.to_dict()
                evaluators.append(evaluators_type_0_item)

        else:
            evaluators = self.evaluators

        expected_routing_configuration_hash = self.expected_routing_configuration_hash

        max_compute_hours: float | None | Unset
        if isinstance(self.max_compute_hours, Unset):
            max_compute_hours = UNSET
        else:
            max_compute_hours = self.max_compute_hours

        methods: None | str | Unset
        if isinstance(self.methods, Unset):
            methods = UNSET
        else:
            methods = self.methods

        metrics: list[dict[str, Any]] | None | Unset
        if isinstance(self.metrics, Unset):
            metrics = UNSET
        elif isinstance(self.metrics, list):
            metrics = []
            for metrics_type_0_item_data in self.metrics:
                metrics_type_0_item = metrics_type_0_item_data.to_dict()
                metrics.append(metrics_type_0_item)

        else:
            metrics = self.metrics

        models: list[dict[str, Any]] | None | Unset
        if isinstance(self.models, Unset):
            models = UNSET
        elif isinstance(self.models, list):
            models = []
            for models_type_0_item_data in self.models:
                models_type_0_item = models_type_0_item_data.to_dict()
                models.append(models_type_0_item)

        else:
            models = self.models

        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        organization_routing: str | Unset = UNSET
        if not isinstance(self.organization_routing, Unset):
            organization_routing = self.organization_routing.value

        remove: dict[str, Any] | Unset = UNSET
        if not isinstance(self.remove, Unset):
            remove = self.remove.to_dict()

        results_config: dict[str, Any] | None | Unset
        if isinstance(self.results_config, Unset):
            results_config = UNSET
        elif isinstance(self.results_config, ResultsConfigIn):
            results_config = self.results_config.to_dict()
        else:
            results_config = self.results_config

        router = self.router

        routing: dict[str, Any] | Unset = UNSET
        if not isinstance(self.routing, Unset):
            routing = self.routing.to_dict()

        subtasks: list[dict[str, Any]] | None | Unset
        if isinstance(self.subtasks, Unset):
            subtasks = UNSET
        elif isinstance(self.subtasks, list):
            subtasks = []
            for subtasks_type_0_item_data in self.subtasks:
                subtasks_type_0_item = subtasks_type_0_item_data.to_dict()
                subtasks.append(subtasks_type_0_item)

        else:
            subtasks = self.subtasks

        task: None | str | Unset
        if isinstance(self.task, Unset):
            task = UNSET
        elif isinstance(self.task, UpdateBenchmarkRequestTaskType0):
            task = self.task.value
        else:
            task = self.task

        task_label: None | str | Unset
        if isinstance(self.task_label, Unset):
            task_label = UNSET
        else:
            task_label = self.task_label

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "benchmarkId": benchmark_id,
            }
        )
        if author is not UNSET:
            field_dict["author"] = author
        if auto_run is not UNSET:
            field_dict["autoRun"] = auto_run
        if citation is not UNSET:
            field_dict["citation"] = citation
        if description is not UNSET:
            field_dict["description"] = description
        if evaluators is not UNSET:
            field_dict["evaluators"] = evaluators
        if expected_routing_configuration_hash is not UNSET:
            field_dict["expectedRoutingConfigurationHash"] = expected_routing_configuration_hash
        if max_compute_hours is not UNSET:
            field_dict["maxComputeHours"] = max_compute_hours
        if methods is not UNSET:
            field_dict["methods"] = methods
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if models is not UNSET:
            field_dict["models"] = models
        if name is not UNSET:
            field_dict["name"] = name
        if organization_routing is not UNSET:
            field_dict["organizationRouting"] = organization_routing
        if remove is not UNSET:
            field_dict["remove"] = remove
        if results_config is not UNSET:
            field_dict["resultsConfig"] = results_config
        if router is not UNSET:
            field_dict["router"] = router
        if routing is not UNSET:
            field_dict["routing"] = routing
        if subtasks is not UNSET:
            field_dict["subtasks"] = subtasks
        if task is not UNSET:
            field_dict["task"] = task
        if task_label is not UNSET:
            field_dict["taskLabel"] = task_label

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.evaluator_spec_in import EvaluatorSpecIn
        from ..models.metric_spec_in import MetricSpecIn
        from ..models.model_spec_in import ModelSpecIn
        from ..models.remove_keys import RemoveKeys
        from ..models.results_config_in import ResultsConfigIn
        from ..models.subtask_in import SubtaskIn
        from ..models.update_benchmark_request_routing import UpdateBenchmarkRequestRouting

        d = dict(src_dict)
        benchmark_id = d.pop("benchmarkId")

        def _parse_author(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        author = _parse_author(d.pop("author", UNSET))

        def _parse_auto_run(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        auto_run = _parse_auto_run(d.pop("autoRun", UNSET))

        def _parse_citation(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        citation = _parse_citation(d.pop("citation", UNSET))

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        def _parse_evaluators(data: object) -> list[EvaluatorSpecIn] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                evaluators_type_0 = []
                _evaluators_type_0 = data
                for evaluators_type_0_item_data in _evaluators_type_0:
                    evaluators_type_0_item = EvaluatorSpecIn.from_dict(evaluators_type_0_item_data)

                    evaluators_type_0.append(evaluators_type_0_item)

                return evaluators_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[EvaluatorSpecIn] | None | Unset, data)

        evaluators = _parse_evaluators(d.pop("evaluators", UNSET))

        expected_routing_configuration_hash = d.pop("expectedRoutingConfigurationHash", UNSET)

        def _parse_max_compute_hours(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        max_compute_hours = _parse_max_compute_hours(d.pop("maxComputeHours", UNSET))

        def _parse_methods(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        methods = _parse_methods(d.pop("methods", UNSET))

        def _parse_metrics(data: object) -> list[MetricSpecIn] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                metrics_type_0 = []
                _metrics_type_0 = data
                for metrics_type_0_item_data in _metrics_type_0:
                    metrics_type_0_item = MetricSpecIn.from_dict(metrics_type_0_item_data)

                    metrics_type_0.append(metrics_type_0_item)

                return metrics_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[MetricSpecIn] | None | Unset, data)

        metrics = _parse_metrics(d.pop("metrics", UNSET))

        def _parse_models(data: object) -> list[ModelSpecIn] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                models_type_0 = []
                _models_type_0 = data
                for models_type_0_item_data in _models_type_0:
                    models_type_0_item = ModelSpecIn.from_dict(models_type_0_item_data)

                    models_type_0.append(models_type_0_item)

                return models_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[ModelSpecIn] | None | Unset, data)

        models = _parse_models(d.pop("models", UNSET))

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        _organization_routing = d.pop("organizationRouting", UNSET)
        organization_routing: UpdateBenchmarkRequestOrganizationRouting | Unset
        if isinstance(_organization_routing, Unset):
            organization_routing = UNSET
        else:
            organization_routing = UpdateBenchmarkRequestOrganizationRouting(_organization_routing)

        _remove = d.pop("remove", UNSET)
        remove: RemoveKeys | Unset
        if isinstance(_remove, Unset):
            remove = UNSET
        else:
            remove = RemoveKeys.from_dict(_remove)

        def _parse_results_config(data: object) -> None | ResultsConfigIn | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                results_config_type_0 = ResultsConfigIn.from_dict(data)

                return results_config_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | ResultsConfigIn | Unset, data)

        results_config = _parse_results_config(d.pop("resultsConfig", UNSET))

        router = d.pop("router", UNSET)

        _routing = d.pop("routing", UNSET)
        routing: UpdateBenchmarkRequestRouting | Unset
        if isinstance(_routing, Unset):
            routing = UNSET
        else:
            routing = UpdateBenchmarkRequestRouting.from_dict(_routing)

        def _parse_subtasks(data: object) -> list[SubtaskIn] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                subtasks_type_0 = []
                _subtasks_type_0 = data
                for subtasks_type_0_item_data in _subtasks_type_0:
                    subtasks_type_0_item = SubtaskIn.from_dict(subtasks_type_0_item_data)

                    subtasks_type_0.append(subtasks_type_0_item)

                return subtasks_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[SubtaskIn] | None | Unset, data)

        subtasks = _parse_subtasks(d.pop("subtasks", UNSET))

        def _parse_task(data: object) -> None | Unset | UpdateBenchmarkRequestTaskType0:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                task_type_0 = UpdateBenchmarkRequestTaskType0(data)

                return task_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | UpdateBenchmarkRequestTaskType0, data)

        task = _parse_task(d.pop("task", UNSET))

        def _parse_task_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task_label = _parse_task_label(d.pop("taskLabel", UNSET))

        update_benchmark_request = cls(
            benchmark_id=benchmark_id,
            author=author,
            auto_run=auto_run,
            citation=citation,
            description=description,
            evaluators=evaluators,
            expected_routing_configuration_hash=expected_routing_configuration_hash,
            max_compute_hours=max_compute_hours,
            methods=methods,
            metrics=metrics,
            models=models,
            name=name,
            organization_routing=organization_routing,
            remove=remove,
            results_config=results_config,
            router=router,
            routing=routing,
            subtasks=subtasks,
            task=task,
            task_label=task_label,
        )

        return update_benchmark_request
