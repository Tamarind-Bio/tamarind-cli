from enum import Enum


class MetricSpecInBetterType0(str, Enum):
    MAX = "max"
    MIN = "min"

    def __str__(self) -> str:
        return str(self.value)
