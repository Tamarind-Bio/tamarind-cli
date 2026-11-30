from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.molecule_properties_item_properties import MoleculePropertiesItemProperties


T = TypeVar("T", bound="MoleculePropertiesItem")


@_attrs_define
class MoleculePropertiesItem:
    """One molecule's properties: name it by `moleculeId`, or by `name` within the request's group. Exactly one of the two.

    Attributes:
        properties (MoleculePropertiesItemProperties): Merged into the molecule's properties. Keys you send are added or
            overwritten; a key set to `null` is removed; keys you leave out are untouched. Tool scores are not editable
            here. NaN and Infinity are refused.
        molecule_id (None | str | Unset):
        name (None | str | Unset): The molecule's name in the request's `groupId`, which is then required.
    """

    properties: MoleculePropertiesItemProperties
    molecule_id: None | str | Unset = UNSET
    name: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        properties = self.properties.to_dict()

        molecule_id: None | str | Unset
        if isinstance(self.molecule_id, Unset):
            molecule_id = UNSET
        else:
            molecule_id = self.molecule_id

        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "properties": properties,
            }
        )
        if molecule_id is not UNSET:
            field_dict["moleculeId"] = molecule_id
        if name is not UNSET:
            field_dict["name"] = name

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.molecule_properties_item_properties import MoleculePropertiesItemProperties

        d = dict(src_dict)
        properties = MoleculePropertiesItemProperties.from_dict(d.pop("properties"))

        def _parse_molecule_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        molecule_id = _parse_molecule_id(d.pop("moleculeId", UNSET))

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        molecule_properties_item = cls(
            properties=properties,
            molecule_id=molecule_id,
            name=name,
        )

        return molecule_properties_item
