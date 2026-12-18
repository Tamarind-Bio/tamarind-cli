from enum import Enum


class PublicCustomToolGithubStateType0(str, Enum):
    CONNECTING = "connecting"
    ERROR = "error"
    READY = "ready"

    def __str__(self) -> str:
        return str(self.value)
