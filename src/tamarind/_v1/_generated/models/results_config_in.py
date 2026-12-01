from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.analysis_config_in import AnalysisConfigIn
    from ..models.board_config_in import BoardConfigIn
    from ..models.distributions_config_in import DistributionsConfigIn
    from ..models.hardest_config_in import HardestConfigIn
    from ..models.head_to_head_config_in import HeadToHeadConfigIn
    from ..models.intervals_config_in import IntervalsConfigIn
    from ..models.leaderboard_config_in import LeaderboardConfigIn
    from ..models.panel_in import PanelIn
    from ..models.ranking_config_in import RankingConfigIn
    from ..models.results_config_in_colors import ResultsConfigInColors
    from ..models.tabs_config_in import TabsConfigIn


T = TypeVar("T", bound="ResultsConfigIn")


@_attrs_define
class ResultsConfigIn:
    """
    Attributes:
        analysis (AnalysisConfigIn | None | Unset):
        board (BoardConfigIn | None | Unset):
        colors (ResultsConfigInColors | Unset):
        distributions (DistributionsConfigIn | None | Unset):
        hardest (HardestConfigIn | None | Unset):
        head_to_head (HeadToHeadConfigIn | None | Unset):
        hidden_models (list[str] | Unset):
        hidden_properties (list[str] | Unset):
        intervals (IntervalsConfigIn | None | Unset):
        leaderboard (LeaderboardConfigIn | None | Unset):
        metric_order (list[str] | Unset):
        panels (list[PanelIn] | Unset):
        ranking (None | RankingConfigIn | Unset):
        structures (bool | None | Unset):
        tabs (None | TabsConfigIn | Unset):
        truth (list[str] | Unset):
    """

    analysis: AnalysisConfigIn | None | Unset = UNSET
    board: BoardConfigIn | None | Unset = UNSET
    colors: ResultsConfigInColors | Unset = UNSET
    distributions: DistributionsConfigIn | None | Unset = UNSET
    hardest: HardestConfigIn | None | Unset = UNSET
    head_to_head: HeadToHeadConfigIn | None | Unset = UNSET
    hidden_models: list[str] | Unset = UNSET
    hidden_properties: list[str] | Unset = UNSET
    intervals: IntervalsConfigIn | None | Unset = UNSET
    leaderboard: LeaderboardConfigIn | None | Unset = UNSET
    metric_order: list[str] | Unset = UNSET
    panels: list[PanelIn] | Unset = UNSET
    ranking: None | RankingConfigIn | Unset = UNSET
    structures: bool | None | Unset = UNSET
    tabs: None | TabsConfigIn | Unset = UNSET
    truth: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.analysis_config_in import AnalysisConfigIn
        from ..models.board_config_in import BoardConfigIn
        from ..models.distributions_config_in import DistributionsConfigIn
        from ..models.hardest_config_in import HardestConfigIn
        from ..models.head_to_head_config_in import HeadToHeadConfigIn
        from ..models.intervals_config_in import IntervalsConfigIn
        from ..models.leaderboard_config_in import LeaderboardConfigIn
        from ..models.ranking_config_in import RankingConfigIn
        from ..models.tabs_config_in import TabsConfigIn

        analysis: dict[str, Any] | None | Unset
        if isinstance(self.analysis, Unset):
            analysis = UNSET
        elif isinstance(self.analysis, AnalysisConfigIn):
            analysis = self.analysis.to_dict()
        else:
            analysis = self.analysis

        board: dict[str, Any] | None | Unset
        if isinstance(self.board, Unset):
            board = UNSET
        elif isinstance(self.board, BoardConfigIn):
            board = self.board.to_dict()
        else:
            board = self.board

        colors: dict[str, Any] | Unset = UNSET
        if not isinstance(self.colors, Unset):
            colors = self.colors.to_dict()

        distributions: dict[str, Any] | None | Unset
        if isinstance(self.distributions, Unset):
            distributions = UNSET
        elif isinstance(self.distributions, DistributionsConfigIn):
            distributions = self.distributions.to_dict()
        else:
            distributions = self.distributions

        hardest: dict[str, Any] | None | Unset
        if isinstance(self.hardest, Unset):
            hardest = UNSET
        elif isinstance(self.hardest, HardestConfigIn):
            hardest = self.hardest.to_dict()
        else:
            hardest = self.hardest

        head_to_head: dict[str, Any] | None | Unset
        if isinstance(self.head_to_head, Unset):
            head_to_head = UNSET
        elif isinstance(self.head_to_head, HeadToHeadConfigIn):
            head_to_head = self.head_to_head.to_dict()
        else:
            head_to_head = self.head_to_head

        hidden_models: list[str] | Unset = UNSET
        if not isinstance(self.hidden_models, Unset):
            hidden_models = self.hidden_models

        hidden_properties: list[str] | Unset = UNSET
        if not isinstance(self.hidden_properties, Unset):
            hidden_properties = self.hidden_properties

        intervals: dict[str, Any] | None | Unset
        if isinstance(self.intervals, Unset):
            intervals = UNSET
        elif isinstance(self.intervals, IntervalsConfigIn):
            intervals = self.intervals.to_dict()
        else:
            intervals = self.intervals

        leaderboard: dict[str, Any] | None | Unset
        if isinstance(self.leaderboard, Unset):
            leaderboard = UNSET
        elif isinstance(self.leaderboard, LeaderboardConfigIn):
            leaderboard = self.leaderboard.to_dict()
        else:
            leaderboard = self.leaderboard

        metric_order: list[str] | Unset = UNSET
        if not isinstance(self.metric_order, Unset):
            metric_order = self.metric_order

        panels: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.panels, Unset):
            panels = []
            for panels_item_data in self.panels:
                panels_item = panels_item_data.to_dict()
                panels.append(panels_item)

        ranking: dict[str, Any] | None | Unset
        if isinstance(self.ranking, Unset):
            ranking = UNSET
        elif isinstance(self.ranking, RankingConfigIn):
            ranking = self.ranking.to_dict()
        else:
            ranking = self.ranking

        structures: bool | None | Unset
        if isinstance(self.structures, Unset):
            structures = UNSET
        else:
            structures = self.structures

        tabs: dict[str, Any] | None | Unset
        if isinstance(self.tabs, Unset):
            tabs = UNSET
        elif isinstance(self.tabs, TabsConfigIn):
            tabs = self.tabs.to_dict()
        else:
            tabs = self.tabs

        truth: list[str] | Unset = UNSET
        if not isinstance(self.truth, Unset):
            truth = self.truth

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if analysis is not UNSET:
            field_dict["analysis"] = analysis
        if board is not UNSET:
            field_dict["board"] = board
        if colors is not UNSET:
            field_dict["colors"] = colors
        if distributions is not UNSET:
            field_dict["distributions"] = distributions
        if hardest is not UNSET:
            field_dict["hardest"] = hardest
        if head_to_head is not UNSET:
            field_dict["headToHead"] = head_to_head
        if hidden_models is not UNSET:
            field_dict["hiddenModels"] = hidden_models
        if hidden_properties is not UNSET:
            field_dict["hiddenProperties"] = hidden_properties
        if intervals is not UNSET:
            field_dict["intervals"] = intervals
        if leaderboard is not UNSET:
            field_dict["leaderboard"] = leaderboard
        if metric_order is not UNSET:
            field_dict["metricOrder"] = metric_order
        if panels is not UNSET:
            field_dict["panels"] = panels
        if ranking is not UNSET:
            field_dict["ranking"] = ranking
        if structures is not UNSET:
            field_dict["structures"] = structures
        if tabs is not UNSET:
            field_dict["tabs"] = tabs
        if truth is not UNSET:
            field_dict["truth"] = truth

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.analysis_config_in import AnalysisConfigIn
        from ..models.board_config_in import BoardConfigIn
        from ..models.distributions_config_in import DistributionsConfigIn
        from ..models.hardest_config_in import HardestConfigIn
        from ..models.head_to_head_config_in import HeadToHeadConfigIn
        from ..models.intervals_config_in import IntervalsConfigIn
        from ..models.leaderboard_config_in import LeaderboardConfigIn
        from ..models.panel_in import PanelIn
        from ..models.ranking_config_in import RankingConfigIn
        from ..models.results_config_in_colors import ResultsConfigInColors
        from ..models.tabs_config_in import TabsConfigIn

        d = dict(src_dict)

        def _parse_analysis(data: object) -> AnalysisConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                analysis_type_0 = AnalysisConfigIn.from_dict(data)

                return analysis_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AnalysisConfigIn | None | Unset, data)

        analysis = _parse_analysis(d.pop("analysis", UNSET))

        def _parse_board(data: object) -> BoardConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                board_type_0 = BoardConfigIn.from_dict(data)

                return board_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(BoardConfigIn | None | Unset, data)

        board = _parse_board(d.pop("board", UNSET))

        _colors = d.pop("colors", UNSET)
        colors: ResultsConfigInColors | Unset
        if isinstance(_colors, Unset):
            colors = UNSET
        else:
            colors = ResultsConfigInColors.from_dict(_colors)

        def _parse_distributions(data: object) -> DistributionsConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                distributions_type_0 = DistributionsConfigIn.from_dict(data)

                return distributions_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DistributionsConfigIn | None | Unset, data)

        distributions = _parse_distributions(d.pop("distributions", UNSET))

        def _parse_hardest(data: object) -> HardestConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                hardest_type_0 = HardestConfigIn.from_dict(data)

                return hardest_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HardestConfigIn | None | Unset, data)

        hardest = _parse_hardest(d.pop("hardest", UNSET))

        def _parse_head_to_head(data: object) -> HeadToHeadConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                head_to_head_type_0 = HeadToHeadConfigIn.from_dict(data)

                return head_to_head_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(HeadToHeadConfigIn | None | Unset, data)

        head_to_head = _parse_head_to_head(d.pop("headToHead", UNSET))

        hidden_models = cast(list[str], d.pop("hiddenModels", UNSET))

        hidden_properties = cast(list[str], d.pop("hiddenProperties", UNSET))

        def _parse_intervals(data: object) -> IntervalsConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                intervals_type_0 = IntervalsConfigIn.from_dict(data)

                return intervals_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(IntervalsConfigIn | None | Unset, data)

        intervals = _parse_intervals(d.pop("intervals", UNSET))

        def _parse_leaderboard(data: object) -> LeaderboardConfigIn | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                leaderboard_type_0 = LeaderboardConfigIn.from_dict(data)

                return leaderboard_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(LeaderboardConfigIn | None | Unset, data)

        leaderboard = _parse_leaderboard(d.pop("leaderboard", UNSET))

        metric_order = cast(list[str], d.pop("metricOrder", UNSET))

        _panels = d.pop("panels", UNSET)
        panels: list[PanelIn] | Unset = UNSET
        if _panels is not UNSET:
            panels = []
            for panels_item_data in _panels:
                panels_item = PanelIn.from_dict(panels_item_data)

                panels.append(panels_item)

        def _parse_ranking(data: object) -> None | RankingConfigIn | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                ranking_type_0 = RankingConfigIn.from_dict(data)

                return ranking_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | RankingConfigIn | Unset, data)

        ranking = _parse_ranking(d.pop("ranking", UNSET))

        def _parse_structures(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        structures = _parse_structures(d.pop("structures", UNSET))

        def _parse_tabs(data: object) -> None | TabsConfigIn | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                tabs_type_0 = TabsConfigIn.from_dict(data)

                return tabs_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | TabsConfigIn | Unset, data)

        tabs = _parse_tabs(d.pop("tabs", UNSET))

        truth = cast(list[str], d.pop("truth", UNSET))

        results_config_in = cls(
            analysis=analysis,
            board=board,
            colors=colors,
            distributions=distributions,
            hardest=hardest,
            head_to_head=head_to_head,
            hidden_models=hidden_models,
            hidden_properties=hidden_properties,
            intervals=intervals,
            leaderboard=leaderboard,
            metric_order=metric_order,
            panels=panels,
            ranking=ranking,
            structures=structures,
            tabs=tabs,
            truth=truth,
        )

        return results_config_in
