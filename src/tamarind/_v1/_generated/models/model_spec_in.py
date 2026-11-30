from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.model_spec_in_kind_type_0 import ModelSpecInKindType0
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.designs_source import DesignsSource
    from ..models.model_spec_in_inputmap import ModelSpecInInputmap
    from ..models.model_spec_in_outputs import ModelSpecInOutputs
    from ..models.model_spec_in_rowsettings import ModelSpecInRowsettings
    from ..models.model_spec_in_settings import ModelSpecInSettings


T = TypeVar("T", bound="ModelSpecIn")


@_attrs_define
class ModelSpecIn:
    """
    Attributes:
        key (str):
        tool (str):
        color (None | str | Unset):
        designs (DesignsSource | None | Unset):
        input_map (ModelSpecInInputmap | Unset):
        kind (ModelSpecInKindType0 | None | Unset):
        label (None | str | Unset):
        model_id (None | str | Unset):
        model_name (None | str | Unset):
        outputs (ModelSpecInOutputs | Unset):
        row_settings (ModelSpecInRowsettings | Unset):
        run (None | str | Unset):
        settings (ModelSpecInSettings | Unset):
    """

    key: str
    tool: str
    color: None | str | Unset = UNSET
    designs: DesignsSource | None | Unset = UNSET
    input_map: ModelSpecInInputmap | Unset = UNSET
    kind: ModelSpecInKindType0 | None | Unset = UNSET
    label: None | str | Unset = UNSET
    model_id: None | str | Unset = UNSET
    model_name: None | str | Unset = UNSET
    outputs: ModelSpecInOutputs | Unset = UNSET
    row_settings: ModelSpecInRowsettings | Unset = UNSET
    run: None | str | Unset = UNSET
    settings: ModelSpecInSettings | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.designs_source import DesignsSource

        key = self.key

        tool = self.tool

        color: None | str | Unset
        if isinstance(self.color, Unset):
            color = UNSET
        else:
            color = self.color

        designs: dict[str, Any] | None | Unset
        if isinstance(self.designs, Unset):
            designs = UNSET
        elif isinstance(self.designs, DesignsSource):
            designs = self.designs.to_dict()
        else:
            designs = self.designs

        input_map: dict[str, Any] | Unset = UNSET
        if not isinstance(self.input_map, Unset):
            input_map = self.input_map.to_dict()

        kind: None | str | Unset
        if isinstance(self.kind, Unset):
            kind = UNSET
        elif isinstance(self.kind, ModelSpecInKindType0):
            kind = self.kind.value
        else:
            kind = self.kind

        label: None | str | Unset
        if isinstance(self.label, Unset):
            label = UNSET
        else:
            label = self.label

        model_id: None | str | Unset
        if isinstance(self.model_id, Unset):
            model_id = UNSET
        else:
            model_id = self.model_id

        model_name: None | str | Unset
        if isinstance(self.model_name, Unset):
            model_name = UNSET
        else:
            model_name = self.model_name

        outputs: dict[str, Any] | Unset = UNSET
        if not isinstance(self.outputs, Unset):
            outputs = self.outputs.to_dict()

        row_settings: dict[str, Any] | Unset = UNSET
        if not isinstance(self.row_settings, Unset):
            row_settings = self.row_settings.to_dict()

        run: None | str | Unset
        if isinstance(self.run, Unset):
            run = UNSET
        else:
            run = self.run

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
        if color is not UNSET:
            field_dict["color"] = color
        if designs is not UNSET:
            field_dict["designs"] = designs
        if input_map is not UNSET:
            field_dict["inputMap"] = input_map
        if kind is not UNSET:
            field_dict["kind"] = kind
        if label is not UNSET:
            field_dict["label"] = label
        if model_id is not UNSET:
            field_dict["modelId"] = model_id
        if model_name is not UNSET:
            field_dict["modelName"] = model_name
        if outputs is not UNSET:
            field_dict["outputs"] = outputs
        if row_settings is not UNSET:
            field_dict["rowSettings"] = row_settings
        if run is not UNSET:
            field_dict["run"] = run
        if settings is not UNSET:
            field_dict["settings"] = settings

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.designs_source import DesignsSource
        from ..models.model_spec_in_inputmap import ModelSpecInInputmap
        from ..models.model_spec_in_outputs import ModelSpecInOutputs
        from ..models.model_spec_in_rowsettings import ModelSpecInRowsettings
        from ..models.model_spec_in_settings import ModelSpecInSettings

        d = dict(src_dict)
        key = d.pop("key")

        tool = d.pop("tool")

        def _parse_color(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        color = _parse_color(d.pop("color", UNSET))

        def _parse_designs(data: object) -> DesignsSource | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                designs_type_0 = DesignsSource.from_dict(data)

                return designs_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DesignsSource | None | Unset, data)

        designs = _parse_designs(d.pop("designs", UNSET))

        _input_map = d.pop("inputMap", UNSET)
        input_map: ModelSpecInInputmap | Unset
        if isinstance(_input_map, Unset):
            input_map = UNSET
        else:
            input_map = ModelSpecInInputmap.from_dict(_input_map)

        def _parse_kind(data: object) -> ModelSpecInKindType0 | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                kind_type_0 = ModelSpecInKindType0(data)

                return kind_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ModelSpecInKindType0 | None | Unset, data)

        kind = _parse_kind(d.pop("kind", UNSET))

        def _parse_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        label = _parse_label(d.pop("label", UNSET))

        def _parse_model_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        model_id = _parse_model_id(d.pop("modelId", UNSET))

        def _parse_model_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        model_name = _parse_model_name(d.pop("modelName", UNSET))

        _outputs = d.pop("outputs", UNSET)
        outputs: ModelSpecInOutputs | Unset
        if isinstance(_outputs, Unset):
            outputs = UNSET
        else:
            outputs = ModelSpecInOutputs.from_dict(_outputs)

        _row_settings = d.pop("rowSettings", UNSET)
        row_settings: ModelSpecInRowsettings | Unset
        if isinstance(_row_settings, Unset):
            row_settings = UNSET
        else:
            row_settings = ModelSpecInRowsettings.from_dict(_row_settings)

        def _parse_run(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        run = _parse_run(d.pop("run", UNSET))

        _settings = d.pop("settings", UNSET)
        settings: ModelSpecInSettings | Unset
        if isinstance(_settings, Unset):
            settings = UNSET
        else:
            settings = ModelSpecInSettings.from_dict(_settings)

        model_spec_in = cls(
            key=key,
            tool=tool,
            color=color,
            designs=designs,
            input_map=input_map,
            kind=kind,
            label=label,
            model_id=model_id,
            model_name=model_name,
            outputs=outputs,
            row_settings=row_settings,
            run=run,
            settings=settings,
        )

        return model_spec_in
