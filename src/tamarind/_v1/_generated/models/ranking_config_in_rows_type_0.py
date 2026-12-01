from enum import Enum


class RankingConfigInRowsType0(str, Enum):
    OWN = "own"
    SHARED = "shared"

    def __str__(self) -> str:
        return str(self.value)
