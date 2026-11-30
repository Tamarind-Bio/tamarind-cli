from enum import Enum


class AnalysisConfigInDesignpick(str, Enum):
    ALL = "all"
    BEST = "best"
    REDUCE = "reduce"

    def __str__(self) -> str:
        return str(self.value)
