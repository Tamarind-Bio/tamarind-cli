from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.recommendation_sequence_input_molecule_type_type_0 import (
    RecommendationSequenceInputMoleculeTypeType0,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="RecommendationSequenceInput")


@_attrs_define
class RecommendationSequenceInput:
    """
    Attributes:
        sequence (str): One protein, DNA or RNA chain, as residue letters (`ACDEFGHIKLMNPQRSTVWYXBZUO`, in either case).
            `*`, `-` and `.` are allowed and whitespace is ignored. Any other character, or only those marks, is 422.
        ccd (None | Unset):
        chain_ids (list[str] | Unset): Optional subset of chains in a structure file. Omit to use all supported chains.
        file_ref (None | Unset):
        id (None | str | Unset): Optional label, used to point at this input in error messages.
        molecule_type (None | RecommendationSequenceInputMoleculeTypeType0 | Unset): Optional molecule type. Specify dna
            or rna for nucleotide sequences that could otherwise be read as protein; explicit DNA uses ACGTN and RNA uses
            ACGUN. Sequence inputs cannot be small_molecule.
        role (None | str | Unset): Optional hint such as heavy, light, antigen, nanobody or ligand. The router infers
            roles where possible and asks for clarification when the task is ambiguous.
        smiles (None | Unset):
    """

    sequence: str
    ccd: None | Unset = UNSET
    chain_ids: list[str] | Unset = UNSET
    file_ref: None | Unset = UNSET
    id: None | str | Unset = UNSET
    molecule_type: None | RecommendationSequenceInputMoleculeTypeType0 | Unset = UNSET
    role: None | str | Unset = UNSET
    smiles: None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        sequence = self.sequence

        ccd = self.ccd

        chain_ids: list[str] | Unset = UNSET
        if not isinstance(self.chain_ids, Unset):
            chain_ids = self.chain_ids

        file_ref = self.file_ref

        id: None | str | Unset
        if isinstance(self.id, Unset):
            id = UNSET
        else:
            id = self.id

        molecule_type: None | str | Unset
        if isinstance(self.molecule_type, Unset):
            molecule_type = UNSET
        elif isinstance(self.molecule_type, RecommendationSequenceInputMoleculeTypeType0):
            molecule_type = self.molecule_type.value
        else:
            molecule_type = self.molecule_type

        role: None | str | Unset
        if isinstance(self.role, Unset):
            role = UNSET
        else:
            role = self.role

        smiles = self.smiles

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "sequence": sequence,
            }
        )
        if ccd is not UNSET:
            field_dict["ccd"] = ccd
        if chain_ids is not UNSET:
            field_dict["chainIds"] = chain_ids
        if file_ref is not UNSET:
            field_dict["fileRef"] = file_ref
        if id is not UNSET:
            field_dict["id"] = id
        if molecule_type is not UNSET:
            field_dict["moleculeType"] = molecule_type
        if role is not UNSET:
            field_dict["role"] = role
        if smiles is not UNSET:
            field_dict["smiles"] = smiles

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        sequence = d.pop("sequence")

        ccd = d.pop("ccd", UNSET)

        chain_ids = cast(list[str], d.pop("chainIds", UNSET))

        file_ref = d.pop("fileRef", UNSET)

        def _parse_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        id = _parse_id(d.pop("id", UNSET))

        def _parse_molecule_type(
            data: object,
        ) -> None | RecommendationSequenceInputMoleculeTypeType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                molecule_type_type_0 = RecommendationSequenceInputMoleculeTypeType0(data)

                return molecule_type_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | RecommendationSequenceInputMoleculeTypeType0 | Unset, data)

        molecule_type = _parse_molecule_type(d.pop("moleculeType", UNSET))

        def _parse_role(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        role = _parse_role(d.pop("role", UNSET))

        smiles = d.pop("smiles", UNSET)

        recommendation_sequence_input = cls(
            sequence=sequence,
            ccd=ccd,
            chain_ids=chain_ids,
            file_ref=file_ref,
            id=id,
            molecule_type=molecule_type,
            role=role,
            smiles=smiles,
        )

        return recommendation_sequence_input
