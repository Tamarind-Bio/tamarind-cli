from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.recommendation_structure_input_molecule_type import (
    RecommendationStructureInputMoleculeType,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="RecommendationStructureInput")


@_attrs_define
class RecommendationStructureInput:
    """
    Attributes:
        file_ref (str): Existing uploaded file: molecule:<molecule UUID>:<file UUID>. Use the molecule id and files
            entries’ fileId from GET /molecules/{moleculeId}, or searchMolecules(full=true) in MCP. Access is checked for
            the caller.
        ccd (None | Unset):
        chain_ids (list[str] | Unset): Optional polymer-chain subset. Omit to use all chains. Unsupported ligand or
            modified residues are rejected rather than silently removed.
        id (None | str | Unset): Optional label, used to point at this input in error messages.
        molecule_type (RecommendationStructureInputMoleculeType | Unset): Optional known molecular type.
        role (None | str | Unset): Optional biological role for one selected chain, such as heavy, light, or antigen.
            Omit for a multi-chain complex, or select one chain with chainIds.
        sequence (None | Unset):
        smiles (None | Unset):
    """

    file_ref: str
    ccd: None | Unset = UNSET
    chain_ids: list[str] | Unset = UNSET
    id: None | str | Unset = UNSET
    molecule_type: RecommendationStructureInputMoleculeType | Unset = UNSET
    role: None | str | Unset = UNSET
    sequence: None | Unset = UNSET
    smiles: None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        file_ref = self.file_ref

        ccd = self.ccd

        chain_ids: list[str] | Unset = UNSET
        if not isinstance(self.chain_ids, Unset):
            chain_ids = self.chain_ids

        id: None | str | Unset
        if isinstance(self.id, Unset):
            id = UNSET
        else:
            id = self.id

        molecule_type: str | Unset = UNSET
        if not isinstance(self.molecule_type, Unset):
            molecule_type = self.molecule_type.value

        role: None | str | Unset
        if isinstance(self.role, Unset):
            role = UNSET
        else:
            role = self.role

        sequence = self.sequence

        smiles = self.smiles

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "fileRef": file_ref,
            }
        )
        if ccd is not UNSET:
            field_dict["ccd"] = ccd
        if chain_ids is not UNSET:
            field_dict["chainIds"] = chain_ids
        if id is not UNSET:
            field_dict["id"] = id
        if molecule_type is not UNSET:
            field_dict["moleculeType"] = molecule_type
        if role is not UNSET:
            field_dict["role"] = role
        if sequence is not UNSET:
            field_dict["sequence"] = sequence
        if smiles is not UNSET:
            field_dict["smiles"] = smiles

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        file_ref = d.pop("fileRef")

        ccd = d.pop("ccd", UNSET)

        chain_ids = cast(list[str], d.pop("chainIds", UNSET))

        def _parse_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        id = _parse_id(d.pop("id", UNSET))

        _molecule_type = d.pop("moleculeType", UNSET)
        molecule_type: RecommendationStructureInputMoleculeType | Unset
        if isinstance(_molecule_type, Unset):
            molecule_type = UNSET
        else:
            molecule_type = RecommendationStructureInputMoleculeType(_molecule_type)

        def _parse_role(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        role = _parse_role(d.pop("role", UNSET))

        sequence = d.pop("sequence", UNSET)

        smiles = d.pop("smiles", UNSET)

        recommendation_structure_input = cls(
            file_ref=file_ref,
            ccd=ccd,
            chain_ids=chain_ids,
            id=id,
            molecule_type=molecule_type,
            role=role,
            sequence=sequence,
            smiles=smiles,
        )

        return recommendation_structure_input
