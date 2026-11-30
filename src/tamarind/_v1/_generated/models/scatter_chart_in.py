from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.property_axis_in import PropertyAxisIn


T = TypeVar("T", bound="ScatterChartIn")


@_attrs_define
class ScatterChartIn:
    """One point per input and model: metric `x` against metric `y`, coloured by model. Either axis may instead be a row
    property (`{"property": "log10_kd"}`), plotting each model's metric against a measured value.

        Attributes:
            type_ (Literal['scatter']):
            x (PropertyAxisIn | str):
            y (PropertyAxisIn | str):
            fit_line (bool | Unset):  Default: False.
            title (None | str | Unset):
    """

    type_: Literal["scatter"]
    x: PropertyAxisIn | str
    y: PropertyAxisIn | str
    fit_line: bool | Unset = False
    title: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.property_axis_in import PropertyAxisIn

        type_ = self.type_

        x: dict[str, Any] | str
        if isinstance(self.x, PropertyAxisIn):
            x = self.x.to_dict()
        else:
            x = self.x

        y: dict[str, Any] | str
        if isinstance(self.y, PropertyAxisIn):
            y = self.y.to_dict()
        else:
            y = self.y

        fit_line = self.fit_line

        title: None | str | Unset
        if isinstance(self.title, Unset):
            title = UNSET
        else:
            title = self.title

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "type": type_,
                "x": x,
                "y": y,
            }
        )
        if fit_line is not UNSET:
            field_dict["fitLine"] = fit_line
        if title is not UNSET:
            field_dict["title"] = title

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.property_axis_in import PropertyAxisIn

        d = dict(src_dict)
        type_ = cast(Literal["scatter"], d.pop("type"))
        if type_ != "scatter":
            raise ValueError(f"type must match const 'scatter', got '{type_}'")

        def _parse_x(data: object) -> PropertyAxisIn | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                x_type_1 = PropertyAxisIn.from_dict(data)

                return x_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(PropertyAxisIn | str, data)

        x = _parse_x(d.pop("x"))

        def _parse_y(data: object) -> PropertyAxisIn | str:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                y_type_1 = PropertyAxisIn.from_dict(data)

                return y_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(PropertyAxisIn | str, data)

        y = _parse_y(d.pop("y"))

        fit_line = d.pop("fitLine", UNSET)

        def _parse_title(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        title = _parse_title(d.pop("title", UNSET))

        scatter_chart_in = cls(
            type_=type_,
            x=x,
            y=y,
            fit_line=fit_line,
            title=title,
        )

        return scatter_chart_in
