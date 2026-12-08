from enum import Enum


class RecommendationCcdInputMoleculeTypeType0(str, Enum):
    SMALL_MOLECULE = "small_molecule"

    def __str__(self) -> str:
        return str(self.value)
