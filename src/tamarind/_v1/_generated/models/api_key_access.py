from enum import Enum


class ApiKeyAccess(str, Enum):
    CUSTOM = "custom"
    FULL = "full"
    READ = "read"

    def __str__(self) -> str:
        return str(self.value)
