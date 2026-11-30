from enum import Enum


class BenchmarkLeaderboardEntryTask(str, Enum):
    CUSTOM = "custom"
    DESIGN = "design"
    PROPERTY_PREDICTION = "property_prediction"
    STRUCTURE_PREDICTION = "structure_prediction"

    def __str__(self) -> str:
        return str(self.value)
