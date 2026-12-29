from enum import Enum


class PublicUpdateCustomToolRequestMemoryType0(str, Enum):
    VALUE_0 = "8Gi"
    VALUE_1 = "12Gi"
    VALUE_10 = "180Gi"
    VALUE_11 = "192Gi"
    VALUE_12 = "256Gi"
    VALUE_13 = "340Gi"
    VALUE_14 = "384Gi"
    VALUE_15 = "448Gi"
    VALUE_16 = "512Gi"
    VALUE_17 = "1024Gi"
    VALUE_2 = "16Gi"
    VALUE_3 = "24Gi"
    VALUE_4 = "32Gi"
    VALUE_5 = "48Gi"
    VALUE_6 = "64Gi"
    VALUE_7 = "90Gi"
    VALUE_8 = "96Gi"
    VALUE_9 = "128Gi"

    def __str__(self) -> str:
        return str(self.value)
