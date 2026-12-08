from enum import Enum


class RecommendationStructureInputMoleculeType(str, Enum):
    DNA = "dna"
    PEPTIDE = "peptide"
    PROTEIN = "protein"
    RNA = "rna"
    SMALL_MOLECULE = "small_molecule"

    def __str__(self) -> str:
        return str(self.value)
