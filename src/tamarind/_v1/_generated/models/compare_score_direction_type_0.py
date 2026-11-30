from enum import Enum


class CompareScoreDirectionType0(str, Enum):
    HIGHER = "higher"
    LOWER = "lower"

    def __str__(self) -> str:
        return str(self.value)
