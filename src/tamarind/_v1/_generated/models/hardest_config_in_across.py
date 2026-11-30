from enum import Enum


class HardestConfigInAcross(str, Enum):
    MEAN = "mean"
    MIN = "min"
    MODEL = "model"

    def __str__(self) -> str:
        return str(self.value)
