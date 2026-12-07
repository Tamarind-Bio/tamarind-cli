from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.recommendation_smiles_input_molecule_type_type_0 import (
    RecommendationSmilesInputMoleculeTypeType0,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="RecommendationSmilesInput")


@_attrs_define
class RecommendationSmilesInput:
    """
    Attributes:
        smiles (str): A ligand, as SMILES.
        ccd (None | Unset):
        chain_ids (list[str] | Unset): Optional subset of chains in a structure file. Omit to use all supported chains.
        file_ref (None | Unset):
        id (None | str | Unset): Optional label, used to point at this input in error messages.
        molecule_type (None | RecommendationSmilesInputMoleculeTypeType0 | Unset): Optional small-molecule type.
        role (None | str | Unset): Optional hint such as heavy, light, antigen, nanobody or ligand. The router infers
            roles where possible and asks for clarification when the task is ambiguous.
        sequence (None | Unset):
    """

    smiles: str
    ccd: None | Unset = UNSET
    chain_ids: list[str] | Unset = UNSET
    file_ref: None | Unset = UNSET
    id: None | str | Unset = UNSET
    molecule_type: None | RecommendationSmilesInputMoleculeTypeType0 | Unset = UNSET
    role: None | str | Unset = UNSET
    sequence: None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        smiles = self.smiles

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
        elif isinstance(self.molecule_type, RecommendationSmilesInputMoleculeTypeType0):
            molecule_type = self.molecule_type.value
        else:
            molecule_type = self.molecule_type

        role: None | str | Unset
        if isinstance(self.role, Unset):
            role = UNSET
        else:
            role = self.role

        sequence = self.sequence

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "smiles": smiles,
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
        if sequence is not UNSET:
            field_dict["sequence"] = sequence

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        smiles = d.pop("smiles")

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
        ) -> None | RecommendationSmilesInputMoleculeTypeType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                molecule_type_type_0 = RecommendationSmilesInputMoleculeTypeType0(data)

                return molecule_type_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | RecommendationSmilesInputMoleculeTypeType0 | Unset, data)

        molecule_type = _parse_molecule_type(d.pop("moleculeType", UNSET))

        def _parse_role(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        role = _parse_role(d.pop("role", UNSET))

        sequence = d.pop("sequence", UNSET)

        recommendation_smiles_input = cls(
            smiles=smiles,
            ccd=ccd,
            chain_ids=chain_ids,
            file_ref=file_ref,
            id=id,
            molecule_type=molecule_type,
            role=role,
            sequence=sequence,
        )

        return recommendation_smiles_input
