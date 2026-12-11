from enum import Enum


class PublicUpdateCustomToolRequestGpuTypeType0(str, Enum):
    A10 = "A10"
    A100 = "A100"
    B200 = "B200"
    H100 = "H100"
    H200 = "H200"
    L4 = "L4"
    L40S = "L40S"
    NONE = "None"
    RTX_PRO_6000 = "RTX-PRO-6000"
    T4 = "T4"

    def __str__(self) -> str:
        return str(self.value)
