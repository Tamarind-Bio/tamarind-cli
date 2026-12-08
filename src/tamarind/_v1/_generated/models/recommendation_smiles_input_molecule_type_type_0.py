from enum import Enum


class RecommendationSmilesInputMoleculeTypeType0(str, Enum):
    SMALL_MOLECULE = "small_molecule"

    def __str__(self) -> str:
        return str(self.value)
