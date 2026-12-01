from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.molecule_properties_item import MoleculePropertiesItem


T = TypeVar("T", bound="UpdateMoleculePropertiesRequest")


@_attrs_define
class UpdateMoleculePropertiesRequest:
    """Body for `PATCH /molecules/properties`: different properties for many molecules in one request.

    Attributes:
        items (list[MoleculePropertiesItem]):
        group_id (None | str | Unset): The group the molecules are in, by id (a UUID). Required when any item is keyed
            by `name`. With it, only this group's molecules are written; an id outside it is reported in `notFound`.
    """

    items: list[MoleculePropertiesItem]
    group_id: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        group_id: None | str | Unset
        if isinstance(self.group_id, Unset):
            group_id = UNSET
        else:
            group_id = self.group_id

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "items": items,
            }
        )
        if group_id is not UNSET:
            field_dict["groupId"] = group_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.molecule_properties_item import MoleculePropertiesItem

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = MoleculePropertiesItem.from_dict(items_item_data)

            items.append(items_item)

        def _parse_group_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        group_id = _parse_group_id(d.pop("groupId", UNSET))

        update_molecule_properties_request = cls(
            items=items,
            group_id=group_id,
        )

        return update_molecule_properties_request
