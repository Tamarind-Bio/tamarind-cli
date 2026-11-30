from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.rows_by_group import RowsByGroup
    from ..models.rows_by_property import RowsByProperty
    from ..models.subtask_in_modelsettings import SubtaskInModelsettings


T = TypeVar("T", bound="SubtaskIn")


@_attrs_define
class SubtaskIn:
    """A slice of the benchmark's rows scored by its own evaluators and metrics (FoldBench's protein-protein,
    antibody-antigen and protein-ligand tasks in one benchmark).

    `evaluators` and `metrics` name the benchmark's own evaluator and metric keys. An evaluator named by one or more
    subtasks runs only on their rows; one named by none runs on every row, as without subtasks. A metric named by a
    subtask is shown on its tab over its rows, and on the overall view pooled over every subtask that names it. A
    metric named by none goes where the evaluators it reads run (when all of them are subtasks'), else applies to
    every row. `modelSettings` overrides a model's settings on the subtask's rows (model key -> settings). A row may
    match several subtasks.

    Once a subtask has results, what decided its jobs is locked: `rows`, the `evaluators` it names (it may gain more)
    and `modelSettings`. `label`, `order` and `metrics` change freely.

        Attributes:
            key (str):
            rows (RowsByGroup | RowsByProperty):
            evaluators (list[str] | Unset):
            label (None | str | Unset):
            metrics (list[str] | Unset):
            model_settings (SubtaskInModelsettings | Unset):
            order (int | None | Unset):
    """

    key: str
    rows: RowsByGroup | RowsByProperty
    evaluators: list[str] | Unset = UNSET
    label: None | str | Unset = UNSET
    metrics: list[str] | Unset = UNSET
    model_settings: SubtaskInModelsettings | Unset = UNSET
    order: int | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.rows_by_property import RowsByProperty

        key = self.key

        rows: dict[str, Any]
        if isinstance(self.rows, RowsByProperty):
            rows = self.rows.to_dict()
        else:
            rows = self.rows.to_dict()

        evaluators: list[str] | Unset = UNSET
        if not isinstance(self.evaluators, Unset):
            evaluators = self.evaluators

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        metrics: list[str] | Unset = UNSET
        if not isinstance(self.metrics, Unset):
            metrics = self.metrics

        model_settings: dict[str, Any] | Unset = UNSET
        if not isinstance(self.model_settings, Unset):
            model_settings = self.model_settings.to_dict()

        order: int | None | Unset
        if isinstance(self.order, Unset):
            order = UNSET
        else:
            order = self.order

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "key": key,
                "rows": rows,
            }
        )
        if evaluators is not UNSET:
            field_dict["evaluators"] = evaluators
        if label is not UNSET:
            field_dict["label"] = label
        if metrics is not UNSET:
            field_dict["metrics"] = metrics
        if model_settings is not UNSET:
            field_dict["modelSettings"] = model_settings
        if order is not UNSET:
            field_dict["order"] = order

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rows_by_group import RowsByGroup
        from ..models.rows_by_property import RowsByProperty
        from ..models.subtask_in_modelsettings import SubtaskInModelsettings

        d = dict(src_dict)
        key = d.pop("key")

        def _parse_rows(data: object) -> RowsByGroup | RowsByProperty:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                rows_type_0 = RowsByProperty.from_dict(data)

                return rows_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            rows_type_1 = RowsByGroup.from_dict(data)

            return rows_type_1

        rows = _parse_rows(d.pop("rows"))

        evaluators = cast(list[str], d.pop("evaluators", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        metrics = cast(list[str], d.pop("metrics", UNSET))

        _model_settings = d.pop("modelSettings", UNSET)
        model_settings: SubtaskInModelsettings | Unset
        if isinstance(_model_settings, Unset):
            model_settings = UNSET
        else:
            model_settings = SubtaskInModelsettings.from_dict(_model_settings)

        def _parse_order(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        order = _parse_order(d.pop("order", UNSET))

        subtask_in = cls(
            key=key,
            rows=rows,
            evaluators=evaluators,
            label=label,
            metrics=metrics,
            model_settings=model_settings,
            order=order,
        )

        return subtask_in
