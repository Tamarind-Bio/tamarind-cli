from enum import Enum


class ColorTierInColor(str, Enum):
    BLUE = "blue"
    GRAY = "gray"
    GREEN = "green"
    LIGHTGREEN = "lightgreen"
    ORANGE = "orange"
    PURPLE = "purple"
    RED = "red"
    YELLOW = "yellow"

    def __str__(self) -> str:
        return str(self.value)
