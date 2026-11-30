from enum import Enum


class BoardConfigInBestinrow(str, Enum):
    OFF = "off"
    TIES = "ties"
    UNIQUE = "unique"

    def __str__(self) -> str:
        return str(self.value)
