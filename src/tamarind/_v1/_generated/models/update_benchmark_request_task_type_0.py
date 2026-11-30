from enum import Enum


class UpdateBenchmarkRequestTaskType0(str, Enum):
    CUSTOM = "custom"
    DESIGN = "design"
    PROPERTY_PREDICTION = "property_prediction"
    STRUCTURE_PREDICTION = "structure_prediction"

    def __str__(self) -> str:
        return str(self.value)
