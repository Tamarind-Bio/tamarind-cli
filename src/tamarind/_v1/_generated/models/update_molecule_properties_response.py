from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.molecule_properties_outcome import MoleculePropertiesOutcome


T = TypeVar("T", bound="UpdateMoleculePropertiesResponse")


@_attrs_define
class UpdateMoleculePropertiesResponse:
    """
    Attributes:
        ambiguous (list[MoleculePropertiesOutcome]): Names carried by more than one molecule in the group. Names are
            normally unique within a group; when one isn't, its items are listed here and nothing is written for them. Send
            their `moleculeId` instead.
        not_found (list[MoleculePropertiesOutcome]): Ids or names that resolved to no molecule you can write (in
            `groupId`, when given).
        rejected (list[MoleculePropertiesOutcome]): Molecules a guard refused, with the reason: a key that shadows a
            tool score, a value the group's schema rejects, or an item with no properties.
        updated (int): Molecules written. Items naming the same molecule count once.
    """

    ambiguous: list[MoleculePropertiesOutcome]
    not_found: list[MoleculePropertiesOutcome]
    rejected: list[MoleculePropertiesOutcome]
    updated: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ambiguous = []
        for ambiguous_item_data in self.ambiguous:
            ambiguous_item = ambiguous_item_data.to_dict()
            ambiguous.append(ambiguous_item)

        not_found = []
        for not_found_item_data in self.not_found:
            not_found_item = not_found_item_data.to_dict()
            not_found.append(not_found_item)

        rejected = []
        for rejected_item_data in self.rejected:
            rejected_item = rejected_item_data.to_dict()
            rejected.append(rejected_item)

        updated = self.updated

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ambiguous": ambiguous,
                "notFound": not_found,
                "rejected": rejected,
                "updated": updated,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.molecule_properties_outcome import MoleculePropertiesOutcome

        d = dict(src_dict)
        ambiguous = []
        _ambiguous = d.pop("ambiguous")
        for ambiguous_item_data in _ambiguous:
            ambiguous_item = MoleculePropertiesOutcome.from_dict(ambiguous_item_data)

            ambiguous.append(ambiguous_item)

        not_found = []
        _not_found = d.pop("notFound")
        for not_found_item_data in _not_found:
            not_found_item = MoleculePropertiesOutcome.from_dict(not_found_item_data)

            not_found.append(not_found_item)

        rejected = []
        _rejected = d.pop("rejected")
        for rejected_item_data in _rejected:
            rejected_item = MoleculePropertiesOutcome.from_dict(rejected_item_data)

            rejected.append(rejected_item)

        updated = d.pop("updated")

        update_molecule_properties_response = cls(
            ambiguous=ambiguous,
            not_found=not_found,
            rejected=rejected,
            updated=updated,
        )

        update_molecule_properties_response.additional_properties = d
        return update_molecule_properties_response

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
