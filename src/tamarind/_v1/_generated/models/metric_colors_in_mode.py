from enum import Enum


class MetricColorsInMode(str, Enum):
    CUTOFFS = "cutoffs"
    HEATMAP = "heatmap"

    def __str__(self) -> str:
        return str(self.value)
