from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.create_benchmark_request_task import CreateBenchmarkRequestTask
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.create_benchmark_request_routing import CreateBenchmarkRequestRouting
    from ..models.evaluator_spec_in import EvaluatorSpecIn
    from ..models.metric_spec_in import MetricSpecIn
    from ..models.model_spec_in import ModelSpecIn
    from ..models.results_config_in import ResultsConfigIn
    from ..models.subtask_in import SubtaskIn


T = TypeVar("T", bound="CreateBenchmarkRequest")


@_attrs_define
class CreateBenchmarkRequest:
    """Routing setup is validated here, not in recommendation responses. Set taskLabel, router, and routing.primaryMetric
    together when needed. Unrelated edits to older incomplete benchmarks remain allowed. Routing metadata changes do not
    launch compute. Setup warnings and routingResolution explain incomplete input bindings; eligibility does not
    guarantee attributable scores for a particular model version.

        Attributes:
            group_id (str):
            name (str):
            author (str | Unset):  Default: ''.
            auto_run (bool | Unset):  Default: True.
            citation (str | Unset):  Default: ''.
            description (str | Unset):  Default: ''.
            evaluators (list[EvaluatorSpecIn] | Unset):
            max_compute_hours (float | None | Unset):
            methods (str | Unset):  Default: ''.
            metrics (list[MetricSpecIn] | Unset):
            models (list[ModelSpecIn] | Unset):
            results_config (ResultsConfigIn | Unset):
            router (bool | Unset): Allow the router to consider this benchmark. Explicit routing setup requires a taskLabel
                and a ranked primary outcome. Set false to opt out. Default: True.
            routing (CreateBenchmarkRequestRouting | Unset): Optional routing outcome. Inputs and matching methods are
                inferred internally.
            subtasks (list[SubtaskIn] | Unset):
            task (CreateBenchmarkRequestTask | Unset):  Default: CreateBenchmarkRequestTask.CUSTOM.
            task_label (None | str | Unset): Plain-language task measured by this benchmark. Required when explicitly
                enabling routing. This is separate from the broad task category.
    """

    group_id: str
    name: str
    author: str | Unset = ""
    auto_run: bool | Unset = True
    citation: str | Unset = ""
    description: str | Unset = ""
    evaluators: list[EvaluatorSpecIn] | Unset = UNSET
    max_compute_hours: float | None | Unset = UNSET
    methods: str | Unset = ""
    metrics: list[MetricSpecIn] | Unset = UNSET
    models: list[ModelSpecIn] | Unset = UNSET
    results_config: ResultsConfigIn | Unset = UNSET
    router: bool | Unset = True
    routing: CreateBenchmarkRequestRouting | Unset = UNSET
    subtasks: list[SubtaskIn] | Unset = UNSET
    task: CreateBenchmarkRequestTask | Unset = CreateBenchmarkRequestTask.CUSTOM
    task_label: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        group_id = self.group_id

        name = self.name

        author = self.author

        auto_run = self.auto_run

        citation = self.citation

        description = self.description

        evaluators: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.evaluators, Unset):
            evaluators = []
            for evaluators_item_data in self.evaluators:
                evaluators_item = evaluators_item_data.to_dict()
                evaluators.append(evaluators_item)

        max_compute_hours: float | None | Unset
        if isinstance(self.max_compute_hours, Unset):
            max_compute_hours = UNSET
        else:
            max_compute_hours = self.max_compute_hours

        methods = self.methods

        metrics: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.metrics, Unset):
            metrics = []
            for metrics_item_data in self.metrics:
                metrics_item = metrics_item_data.to_dict()
                metrics.append(metrics_item)

        models: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.models, Unset):
            models = []
            for models_item_data in self.models:
                models_item = models_item_data.to_dict()
                models.append(models_item)

        results_config: dict[str, Any] | Unset = UNSET
        if not isinstance(self.results_config, Unset):
            results_config = self.results_config.to_dict()

        router = self.router

        routing: dict[str, Any] | Unset = UNSET
        if not isinstance(self.routing, Unset):
            routing = self.routing.to_dict()

        subtasks: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.subtasks, Unset):
            subtasks = []
            for subtasks_item_data in self.subtasks:
                subtasks_item = subtasks_item_data.to_dict()
                subtasks.append(subtasks_item)

        task: str | Unset = UNSET
        if not isinstance(self.task, Unset):
            task = self.task.value

        task_label: None | str | Unset
        if isinstance(self.task_label, Unset):
            task_label = UNSET
        else:
            task_label = self.task_label

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "groupId": group_id,
                "name": name,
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
        if max_compute_hours is not UNSET:
            field_dict["maxComputeHours"] = max_compute_hours
        if methods is not UNSET:
            field_dict["methods"] = methods
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if models is not UNSET:
            field_dict["models"] = models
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
        from ..models.create_benchmark_request_routing import CreateBenchmarkRequestRouting
        from ..models.evaluator_spec_in import EvaluatorSpecIn
        from ..models.metric_spec_in import MetricSpecIn
        from ..models.model_spec_in import ModelSpecIn
        from ..models.results_config_in import ResultsConfigIn
        from ..models.subtask_in import SubtaskIn

        d = dict(src_dict)
        group_id = d.pop("groupId")

        name = d.pop("name")

        author = d.pop("author", UNSET)

        auto_run = d.pop("autoRun", UNSET)

        citation = d.pop("citation", UNSET)

        description = d.pop("description", UNSET)

        _evaluators = d.pop("evaluators", UNSET)
        evaluators: list[EvaluatorSpecIn] | Unset = UNSET
        if _evaluators is not UNSET:
            evaluators = []
            for evaluators_item_data in _evaluators:
                evaluators_item = EvaluatorSpecIn.from_dict(evaluators_item_data)

                evaluators.append(evaluators_item)

        def _parse_max_compute_hours(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        max_compute_hours = _parse_max_compute_hours(d.pop("maxComputeHours", UNSET))

        methods = d.pop("methods", UNSET)

        _metrics = d.pop("metrics", UNSET)
        metrics: list[MetricSpecIn] | Unset = UNSET
        if _metrics is not UNSET:
            metrics = []
            for metrics_item_data in _metrics:
                metrics_item = MetricSpecIn.from_dict(metrics_item_data)

                metrics.append(metrics_item)

        _models = d.pop("models", UNSET)
        models: list[ModelSpecIn] | Unset = UNSET
        if _models is not UNSET:
            models = []
            for models_item_data in _models:
                models_item = ModelSpecIn.from_dict(models_item_data)

                models.append(models_item)

        _results_config = d.pop("resultsConfig", UNSET)
        results_config: ResultsConfigIn | Unset
        if isinstance(_results_config, Unset):
            results_config = UNSET
        else:
            results_config = ResultsConfigIn.from_dict(_results_config)

        router = d.pop("router", UNSET)

        _routing = d.pop("routing", UNSET)
        routing: CreateBenchmarkRequestRouting | Unset
        if isinstance(_routing, Unset):
            routing = UNSET
        else:
            routing = CreateBenchmarkRequestRouting.from_dict(_routing)

        _subtasks = d.pop("subtasks", UNSET)
        subtasks: list[SubtaskIn] | Unset = UNSET
        if _subtasks is not UNSET:
            subtasks = []
            for subtasks_item_data in _subtasks:
                subtasks_item = SubtaskIn.from_dict(subtasks_item_data)

                subtasks.append(subtasks_item)

        _task = d.pop("task", UNSET)
        task: CreateBenchmarkRequestTask | Unset
        if isinstance(_task, Unset):
            task = UNSET
        else:
            task = CreateBenchmarkRequestTask(_task)

        def _parse_task_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        task_label = _parse_task_label(d.pop("taskLabel", UNSET))

        create_benchmark_request = cls(
            group_id=group_id,
            name=name,
            author=author,
            auto_run=auto_run,
            citation=citation,
            description=description,
            evaluators=evaluators,
            max_compute_hours=max_compute_hours,
            methods=methods,
            metrics=metrics,
            models=models,
            results_config=results_config,
            router=router,
            routing=routing,
            subtasks=subtasks,
            task=task,
            task_label=task_label,
        )

        return create_benchmark_request
