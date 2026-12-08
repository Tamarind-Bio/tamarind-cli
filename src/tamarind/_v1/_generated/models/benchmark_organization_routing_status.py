from enum import Enum


class BenchmarkOrganizationRoutingStatus(str, Enum):
    DISABLED = "disabled"
    ENABLED = "enabled"
    REQUESTED = "requested"

    def __str__(self) -> str:
        return str(self.value)
