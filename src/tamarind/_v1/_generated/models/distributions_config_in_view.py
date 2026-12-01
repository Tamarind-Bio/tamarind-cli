from enum import Enum


class DistributionsConfigInView(str, Enum):
    BARS = "bars"
    CURVES = "curves"

    def __str__(self) -> str:
        return str(self.value)
