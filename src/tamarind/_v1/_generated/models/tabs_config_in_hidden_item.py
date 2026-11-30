from enum import Enum


class TabsConfigInHiddenItem(str, Enum):
    DISTRIBUTIONS = "distributions"
    HEADTOHEAD = "headToHead"
    LEADERBOARD = "leaderboard"
    METHODOLOGY = "methodology"
    PREDICTIONS = "predictions"
    RESULTS = "results"
    WORST = "worst"

    def __str__(self) -> str:
        return str(self.value)
