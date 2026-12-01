from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.compare_score_direction_type_0 import CompareScoreDirectionType0
from ..models.compare_stat import CompareStat
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.design_property_ref import DesignPropertyRef
    from ..models.evaluator_column import EvaluatorColumn
    from ..models.from_property import FromProperty
    from ..models.from_row_score import FromRowScore


T = TypeVar("T", bound="Compare")


@_attrs_define
class Compare:
    """
    Attributes:
        prediction (DesignPropertyRef | EvaluatorColumn | FromProperty | FromRowScore | str):
        stat (CompareStat):
        truth (DesignPropertyRef | EvaluatorColumn | str):
        positive_class (None | str | Unset):
        score_direction (CompareScoreDirectionType0 | None | Unset):
        threshold (float | None | Unset):
        tolerance (float | None | Unset):
        top_fraction (float | None | Unset):
    """

    prediction: DesignPropertyRef | EvaluatorColumn | FromProperty | FromRowScore | str
    stat: CompareStat
    truth: DesignPropertyRef | EvaluatorColumn | str
    positive_class: None | str | Unset = UNSET
    score_direction: CompareScoreDirectionType0 | None | Unset = UNSET
    threshold: float | None | Unset = UNSET
    tolerance: float | None | Unset = UNSET
    top_fraction: float | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.design_property_ref import DesignPropertyRef
        from ..models.evaluator_column import EvaluatorColumn
        from ..models.from_property import FromProperty
        from ..models.from_row_score import FromRowScore

        prediction: dict[str, Any] | str
        if isinstance(self.prediction, EvaluatorColumn):
            prediction = self.prediction.to_dict()
        elif isinstance(self.prediction, FromProperty):
            prediction = self.prediction.to_dict()
        elif isinstance(self.prediction, FromRowScore):
            prediction = self.prediction.to_dict()
        elif isinstance(self.prediction, DesignPropertyRef):
            prediction = self.prediction.to_dict()
        else:
            prediction = self.prediction

        stat = self.stat.value

        truth: dict[str, Any] | str
        if isinstance(self.truth, DesignPropertyRef):
            truth = self.truth.to_dict()
        elif isinstance(self.truth, EvaluatorColumn):
            truth = self.truth.to_dict()
        else:
            truth = self.truth

        positive_class: None | str | Unset
        if isinstance(self.positive_class, Unset):
            positive_class = UNSET
        else:
            positive_class = self.positive_class

        score_direction: None | str | Unset
        if isinstance(self.score_direction, Unset):
            score_direction = UNSET
        elif isinstance(self.score_direction, CompareScoreDirectionType0):
            score_direction = self.score_direction.value
        else:
            score_direction = self.score_direction

        threshold: float | None | Unset
        if isinstance(self.threshold, Unset):
            threshold = UNSET
        else:
            threshold = self.threshold

        tolerance: float | None | Unset
        if isinstance(self.tolerance, Unset):
            tolerance = UNSET
        else:
            tolerance = self.tolerance

        top_fraction: float | None | Unset
        if isinstance(self.top_fraction, Unset):
            top_fraction = UNSET
        else:
            top_fraction = self.top_fraction

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "prediction": prediction,
                "stat": stat,
                "truth": truth,
            }
        )
        if positive_class is not UNSET:
            field_dict["positiveClass"] = positive_class
        if score_direction is not UNSET:
            field_dict["scoreDirection"] = score_direction
        if threshold is not UNSET:
            field_dict["threshold"] = threshold
        if tolerance is not UNSET:
            field_dict["tolerance"] = tolerance
        if top_fraction is not UNSET:
            field_dict["topFraction"] = top_fraction

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.design_property_ref import DesignPropertyRef
        from ..models.evaluator_column import EvaluatorColumn
        from ..models.from_property import FromProperty
        from ..models.from_row_score import FromRowScore

        d = dict(src_dict)

        def _parse_prediction(
            data: object,
        ) -> DesignPropertyRef | EvaluatorColumn | FromProperty | FromRowScore | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                prediction_type_1 = EvaluatorColumn.from_dict(data)

                return prediction_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                prediction_type_2 = FromProperty.from_dict(data)

                return prediction_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                prediction_type_3 = FromRowScore.from_dict(data)

                return prediction_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                prediction_type_4 = DesignPropertyRef.from_dict(data)

                return prediction_type_4
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                DesignPropertyRef | EvaluatorColumn | FromProperty | FromRowScore | str, data
            )

        prediction = _parse_prediction(d.pop("prediction"))

        stat = CompareStat(d.pop("stat"))

        def _parse_truth(data: object) -> DesignPropertyRef | EvaluatorColumn | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                truth_type_1 = DesignPropertyRef.from_dict(data)

                return truth_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                truth_type_2 = EvaluatorColumn.from_dict(data)

                return truth_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DesignPropertyRef | EvaluatorColumn | str, data)

        truth = _parse_truth(d.pop("truth"))

        def _parse_positive_class(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        positive_class = _parse_positive_class(d.pop("positiveClass", UNSET))

        def _parse_score_direction(data: object) -> CompareScoreDirectionType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                score_direction_type_0 = CompareScoreDirectionType0(data)

                return score_direction_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(CompareScoreDirectionType0 | None | Unset, data)

        score_direction = _parse_score_direction(d.pop("scoreDirection", UNSET))

        def _parse_threshold(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        threshold = _parse_threshold(d.pop("threshold", UNSET))

        def _parse_tolerance(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        tolerance = _parse_tolerance(d.pop("tolerance", UNSET))

        def _parse_top_fraction(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        top_fraction = _parse_top_fraction(d.pop("topFraction", UNSET))

        compare = cls(
            prediction=prediction,
            stat=stat,
            truth=truth,
            positive_class=positive_class,
            score_direction=score_direction,
            threshold=threshold,
            tolerance=tolerance,
            top_fraction=top_fraction,
        )

        return compare
