from enum import Enum


class LeaderboardConfigInDir(str, Enum):
    BEST = "best"
    WORST = "worst"

    def __str__(self) -> str:
        return str(self.value)
