from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.metric_spec_in_better_type_0 import MetricSpecInBetterType0
from ..models.metric_spec_in_groupaggregate import MetricSpecInGroupaggregate
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.from_all_of import FromAllOf
    from ..models.from_compare import FromCompare
    from ..models.from_design_property import FromDesignProperty
    from ..models.from_evaluator import FromEvaluator
    from ..models.from_model_output import FromModelOutput
    from ..models.from_property import FromProperty
    from ..models.from_row_score import FromRowScore


T = TypeVar("T", bound="MetricSpecIn")


@_attrs_define
class MetricSpecIn:
    """
    Attributes:
        key (str):
        source (FromAllOf | FromCompare | FromDesignProperty | FromEvaluator | FromModelOutput | FromProperty |
            FromRowScore):
        aggregate (str | Unset):  Default: 'mean'.
        better (MetricSpecInBetterType0 | None | Unset):
        decimals (int | None | Unset):
        design_reduce (str | Unset):  Default: 'mean'.
        group_aggregate (MetricSpecInGroupaggregate | Unset):  Default: MetricSpecInGroupaggregate.MEAN.
        group_by (None | str | Unset):
        label (None | str | Unset):
        ranked (bool | None | Unset):
        tie_margin (float | None | Unset):
    """

    key: str
    source: (
        FromAllOf
        | FromCompare
        | FromDesignProperty
        | FromEvaluator
        | FromModelOutput
        | FromProperty
        | FromRowScore
    )
    aggregate: str | Unset = "mean"
    better: MetricSpecInBetterType0 | None | Unset = UNSET
    decimals: int | None | Unset = UNSET
    design_reduce: str | Unset = "mean"
    group_aggregate: MetricSpecInGroupaggregate | Unset = MetricSpecInGroupaggregate.MEAN
    group_by: None | str | Unset = UNSET
    label: None | str | Unset = UNSET
    ranked: bool | None | Unset = UNSET
    tie_margin: float | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.from_compare import FromCompare
        from ..models.from_design_property import FromDesignProperty
        from ..models.from_evaluator import FromEvaluator
        from ..models.from_model_output import FromModelOutput
        from ..models.from_property import FromProperty
        from ..models.from_row_score import FromRowScore

        key = self.key

        source: dict[str, Any]
        if isinstance(self.source, FromEvaluator):
            source = self.source.to_dict()
        elif isinstance(self.source, FromModelOutput):
            source = self.source.to_dict()
        elif isinstance(self.source, FromProperty):
            source = self.source.to_dict()
        elif isinstance(self.source, FromRowScore):
            source = self.source.to_dict()
        elif isinstance(self.source, FromDesignProperty):
            source = self.source.to_dict()
        elif isinstance(self.source, FromCompare):
            source = self.source.to_dict()
        else:
            source = self.source.to_dict()

        aggregate = self.aggregate

        better: None | str | Unset
        if isinstance(self.better, Unset):
            better = UNSET
        elif isinstance(self.better, MetricSpecInBetterType0):
            better = self.better.value
        else:
            better = self.better

        decimals: int | None | Unset
        if isinstance(self.decimals, Unset):
            decimals = UNSET
        else:
            decimals = self.decimals

        design_reduce = self.design_reduce

        group_aggregate: str | Unset = UNSET
        if not isinstance(self.group_aggregate, Unset):
            group_aggregate = self.group_aggregate.value

        group_by: None | str | Unset
        if isinstance(self.group_by, Unset):
            group_by = UNSET
        else:
            group_by = self.group_by

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        ranked: bool | None | Unset
        if isinstance(self.ranked, Unset):
            ranked = UNSET
        else:
            ranked = self.ranked

        tie_margin: float | None | Unset
        if isinstance(self.tie_margin, Unset):
            tie_margin = UNSET
        else:
            tie_margin = self.tie_margin

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "key": key,
                "source": source,
            }
        )
        if aggregate is not UNSET:
            field_dict["aggregate"] = aggregate
        if better is not UNSET:
            field_dict["better"] = better
        if decimals is not UNSET:
            field_dict["decimals"] = decimals
        if design_reduce is not UNSET:
            field_dict["designReduce"] = design_reduce
        if group_aggregate is not UNSET:
            field_dict["groupAggregate"] = group_aggregate
        if group_by is not UNSET:
            field_dict["groupBy"] = group_by
        if label is not UNSET:
            field_dict["label"] = label
        if ranked is not UNSET:
            field_dict["ranked"] = ranked
        if tie_margin is not UNSET:
            field_dict["tieMargin"] = tie_margin

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.from_all_of import FromAllOf
        from ..models.from_compare import FromCompare
        from ..models.from_design_property import FromDesignProperty
        from ..models.from_evaluator import FromEvaluator
        from ..models.from_model_output import FromModelOutput
        from ..models.from_property import FromProperty
        from ..models.from_row_score import FromRowScore

        d = dict(src_dict)
        key = d.pop("key")

        def _parse_source(
            data: object,
        ) -> (
            FromAllOf
            | FromCompare
            | FromDesignProperty
            | FromEvaluator
            | FromModelOutput
            | FromProperty
            | FromRowScore
        ):
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_0 = FromEvaluator.from_dict(data)

                return source_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_1 = FromModelOutput.from_dict(data)

                return source_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_2 = FromProperty.from_dict(data)

                return source_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_3 = FromRowScore.from_dict(data)

                return source_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_4 = FromDesignProperty.from_dict(data)

                return source_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_5 = FromCompare.from_dict(data)

                return source_type_5
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            source_type_6 = FromAllOf.from_dict(data)

            return source_type_6

        source = _parse_source(d.pop("source"))

        aggregate = d.pop("aggregate", UNSET)

        def _parse_better(data: object) -> MetricSpecInBetterType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                better_type_0 = MetricSpecInBetterType0(data)

                return better_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(MetricSpecInBetterType0 | None | Unset, data)

        better = _parse_better(d.pop("better", UNSET))

        def _parse_decimals(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        decimals = _parse_decimals(d.pop("decimals", UNSET))

        design_reduce = d.pop("designReduce", UNSET)

        _group_aggregate = d.pop("groupAggregate", UNSET)
        group_aggregate: MetricSpecInGroupaggregate | Unset
        if isinstance(_group_aggregate, Unset):
            group_aggregate = UNSET
        else:
            group_aggregate = MetricSpecInGroupaggregate(_group_aggregate)

        def _parse_group_by(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_by = _parse_group_by(d.pop("groupBy", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        def _parse_ranked(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        ranked = _parse_ranked(d.pop("ranked", UNSET))

        def _parse_tie_margin(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        tie_margin = _parse_tie_margin(d.pop("tieMargin", UNSET))

        metric_spec_in = cls(
            key=key,
            source=source,
            aggregate=aggregate,
            better=better,
            decimals=decimals,
            design_reduce=design_reduce,
            group_aggregate=group_aggregate,
            group_by=group_by,
            label=label,
            ranked=ranked,
            tie_margin=tie_margin,
        )

        return metric_spec_in
