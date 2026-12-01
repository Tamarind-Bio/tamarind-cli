from enum import Enum


class RankingConfigInFailed(str, Enum):
    COUNT = "count"
    SKIP = "skip"

    def __str__(self) -> str:
        return str(self.value)
