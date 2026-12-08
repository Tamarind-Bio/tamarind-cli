from enum import Enum


class BudgetUnit(str, Enum):
    COMPUTEHOURS = "computeHours"

    def __str__(self) -> str:
        return str(self.value)
