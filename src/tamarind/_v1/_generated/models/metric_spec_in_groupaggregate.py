from enum import Enum


class MetricSpecInGroupaggregate(str, Enum):
    MEAN = "mean"
    MEDIAN = "median"

    def __str__(self) -> str:
        return str(self.value)
