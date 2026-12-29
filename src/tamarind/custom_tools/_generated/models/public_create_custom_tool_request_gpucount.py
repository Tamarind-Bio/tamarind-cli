from enum import IntEnum


class PublicCreateCustomToolRequestGpucount(IntEnum):
    VALUE_1 = 1
    VALUE_4 = 4
    VALUE_8 = 8

    def __str__(self) -> str:
        return str(self.value)
