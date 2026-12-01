from enum import Enum


class FromModelOutputChainType1(str, Enum):
    MAX = "max"
    MEAN = "mean"
    MIN = "min"

    def __str__(self) -> str:
        return str(self.value)
