from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="MoleculePropertiesOutcome")


@_attrs_define
class MoleculePropertiesOutcome:
    """An item, or several items naming the same molecule, that was not written as sent.

    Attributes:
        indexes (list[int]): Positions in the request's `items`.
        molecule_id (None | str): The molecule, as sent or as its name resolved. Null for a name that resolved to no
            molecule, or to several.
        molecule_ids (list[str]): For an ambiguous name, every molecule carrying it; empty otherwise.
        name (None | str): The name sent, when the molecule was named by `name`.
        reason (None | str): Why it was refused, on a `rejected` entry; null elsewhere.
    """

    indexes: list[int]
    molecule_id: None | str
    molecule_ids: list[str]
    name: None | str
    reason: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        indexes = self.indexes

        molecule_id: None | str
        molecule_id = self.molecule_id

        molecule_ids = self.molecule_ids

        name: None | str
        name = self.name

        reason: None | str
        reason = self.reason

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "indexes": indexes,
                "moleculeId": molecule_id,
                "moleculeIds": molecule_ids,
                "name": name,
                "reason": reason,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        indexes = cast(list[int], d.pop("indexes"))

        def _parse_molecule_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        molecule_id = _parse_molecule_id(d.pop("moleculeId"))

        molecule_ids = cast(list[str], d.pop("moleculeIds"))

        def _parse_name(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        name = _parse_name(d.pop("name"))

        def _parse_reason(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        reason = _parse_reason(d.pop("reason"))

        molecule_properties_outcome = cls(
            indexes=indexes,
            molecule_id=molecule_id,
            molecule_ids=molecule_ids,
            name=name,
            reason=reason,
        )

        molecule_properties_outcome.additional_properties = d
        return molecule_properties_outcome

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
