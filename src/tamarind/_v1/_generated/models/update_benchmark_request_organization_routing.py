from enum import Enum


class UpdateBenchmarkRequestOrganizationRouting(str, Enum):
    DISABLE = "disable"
    ENABLE = "enable"
    REQUEST = "request"

    def __str__(self) -> str:
        return str(self.value)
