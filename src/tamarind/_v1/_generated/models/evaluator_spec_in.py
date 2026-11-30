from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.evaluator_spec_in_inputmap import EvaluatorSpecInInputmap
    from ..models.evaluator_spec_in_rowsettings import EvaluatorSpecInRowsettings
    from ..models.evaluator_spec_in_settings import EvaluatorSpecInSettings


T = TypeVar("T", bound="EvaluatorSpecIn")


@_attrs_define
class EvaluatorSpecIn:
    """
    Attributes:
        key (str):
        tool (str):
        applies_to (list[str] | Literal['all'] | Unset):  Default: 'all'.
        input_map (EvaluatorSpecInInputmap | Unset):
        label (None | str | Unset):
        row_settings (EvaluatorSpecInRowsettings | Unset):
        settings (EvaluatorSpecInSettings | Unset):
    """

    key: str
    tool: str
    applies_to: list[str] | Literal["all"] | Unset = "all"
    input_map: EvaluatorSpecInInputmap | Unset = UNSET
    label: None | str | Unset = UNSET
    row_settings: EvaluatorSpecInRowsettings | Unset = UNSET
    settings: EvaluatorSpecInSettings | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        key = self.key

        tool = self.tool

        applies_to: list[str] | Literal["all"] | Unset
        if isinstance(self.applies_to, Unset):
            applies_to = UNSET
        elif isinstance(self.applies_to, list):
            applies_to = self.applies_to

        else:
            applies_to = self.applies_to

        input_map: dict[str, Any] | Unset = UNSET
        if not isinstance(self.input_map, Unset):
            input_map = self.input_map.to_dict()

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        row_settings: dict[str, Any] | Unset = UNSET
        if not isinstance(self.row_settings, Unset):
            row_settings = self.row_settings.to_dict()

        settings: dict[str, Any] | Unset = UNSET
        if not isinstance(self.settings, Unset):
            settings = self.settings.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "key": key,
                "tool": tool,
            }
        )
        if applies_to is not UNSET:
            field_dict["appliesTo"] = applies_to
        if input_map is not UNSET:
            field_dict["inputMap"] = input_map
        if label is not UNSET:
            field_dict["label"] = label
        if row_settings is not UNSET:
            field_dict["rowSettings"] = row_settings
        if settings is not UNSET:
            field_dict["settings"] = settings

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.evaluator_spec_in_inputmap import EvaluatorSpecInInputmap
        from ..models.evaluator_spec_in_rowsettings import EvaluatorSpecInRowsettings
        from ..models.evaluator_spec_in_settings import EvaluatorSpecInSettings

        d = dict(src_dict)
        key = d.pop("key")

        tool = d.pop("tool")

        def _parse_applies_to(data: object) -> list[str] | Literal["all"] | Unset:
            if isinstance(data, Unset):
                return data
            applies_to_type_0 = cast(Literal["all"], data)
            if applies_to_type_0 != "all":
                raise ValueError(
                    f"appliesTo_type_0 must match const 'all', got '{applies_to_type_0}'"
                )
            return applies_to_type_0
            if not isinstance(data, list):
                raise TypeError()
            applies_to_type_1 = cast(list[str], data)

            return applies_to_type_1

        applies_to = _parse_applies_to(d.pop("appliesTo", UNSET))

        _input_map = d.pop("inputMap", UNSET)
        input_map: EvaluatorSpecInInputmap | Unset
        if isinstance(_input_map, Unset):
            input_map = UNSET
        else:
            input_map = EvaluatorSpecInInputmap.from_dict(_input_map)

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        _row_settings = d.pop("rowSettings", UNSET)
        row_settings: EvaluatorSpecInRowsettings | Unset
        if isinstance(_row_settings, Unset):
            row_settings = UNSET
        else:
            row_settings = EvaluatorSpecInRowsettings.from_dict(_row_settings)

        _settings = d.pop("settings", UNSET)
        settings: EvaluatorSpecInSettings | Unset
        if isinstance(_settings, Unset):
            settings = UNSET
        else:
            settings = EvaluatorSpecInSettings.from_dict(_settings)

        evaluator_spec_in = cls(
            key=key,
            tool=tool,
            applies_to=applies_to,
            input_map=input_map,
            label=label,
            row_settings=row_settings,
            settings=settings,
        )

        return evaluator_spec_in
