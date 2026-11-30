from enum import Enum


class BoxChartInLevelType0(str, Enum):
    DESIGN = "design"
    INPUT = "input"

    def __str__(self) -> str:
        return str(self.value)
