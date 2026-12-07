from enum import Enum


class GetUsageMetric(str, Enum):
    COMPUTEHOURS = "computeHours"
    DOLLARS = "dollars"
    HOURS = "hours"
    JOBS = "jobs"
    LLMCOST = "llmCost"
    LLMTOKENS = "llmTokens"

    def __str__(self) -> str:
        return str(self.value)
