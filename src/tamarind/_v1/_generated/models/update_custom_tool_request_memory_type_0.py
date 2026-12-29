from enum import Enum


class UpdateCustomToolRequestMemoryType0(str, Enum):
    VALUE_0 = "8Gi"
    VALUE_1 = "12Gi"
    VALUE_2 = "24Gi"
    VALUE_3 = "32Gi"
    VALUE_4 = "48Gi"
    VALUE_5 = "64Gi"
    VALUE_6 = "90Gi"
    VALUE_7 = "96Gi"
    VALUE_8 = "180Gi"
    VALUE_14 = "16Gi"
    VALUE_15 = "340Gi"
    VALUE_16 = "512Gi"
    VALUE_17 = "1024Gi"

    def __str__(self) -> str:
        return str(self.value)
