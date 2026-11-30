from enum import Enum


class LeaderboardConfigInStar(str, Enum):
    NONE = "none"
    RANK1 = "rank1"

    def __str__(self) -> str:
        return str(self.value)
