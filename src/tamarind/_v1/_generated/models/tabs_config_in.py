from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.tabs_config_in_hidden_item import TabsConfigInHiddenItem
from ..types import UNSET, Unset

T = TypeVar("T", bound="TabsConfigIn")


@_attrs_define
class TabsConfigIn:
    """
    Attributes:
        hidden (list[TabsConfigInHiddenItem] | Unset):
    """

    hidden: list[TabsConfigInHiddenItem] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        hidden: list[str] | Unset = UNSET
        if not isinstance(self.hidden, Unset):
            hidden = []
            for hidden_item_data in self.hidden:
                hidden_item = hidden_item_data.value
                hidden.append(hidden_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if hidden is not UNSET:
            field_dict["hidden"] = hidden

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _hidden = d.pop("hidden", UNSET)
        hidden: list[TabsConfigInHiddenItem] | Unset = UNSET
        if _hidden is not UNSET:
            hidden = []
            for hidden_item_data in _hidden:
                hidden_item = TabsConfigInHiddenItem(hidden_item_data)

                hidden.append(hidden_item)

        tabs_config_in = cls(
            hidden=hidden,
        )

        return tabs_config_in
