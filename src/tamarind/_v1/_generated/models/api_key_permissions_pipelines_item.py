from enum import Enum


class ApiKeyPermissionsPipelinesItem(str, Enum):
    READ = "read"
    RUN = "run"
    WRITE = "write"

    def __str__(self) -> str:
        return str(self.value)
