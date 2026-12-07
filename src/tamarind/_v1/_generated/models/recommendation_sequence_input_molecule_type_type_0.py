from enum import Enum


class RecommendationSequenceInputMoleculeTypeType0(str, Enum):
    DNA = "dna"
    PEPTIDE = "peptide"
    PROTEIN = "protein"
    RNA = "rna"

    def __str__(self) -> str:
        return str(self.value)
