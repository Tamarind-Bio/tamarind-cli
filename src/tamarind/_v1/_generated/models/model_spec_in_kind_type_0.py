from enum import Enum


class ModelSpecInKindType0(str, Enum):
    DESIGN = "design"
    TOOL = "tool"

    def __str__(self) -> str:
        return str(self.value)
