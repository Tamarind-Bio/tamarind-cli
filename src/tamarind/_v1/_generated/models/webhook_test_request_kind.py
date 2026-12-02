from enum import Enum


class WebhookTestRequestKind(str, Enum):
    BATCH = "batch"
    JOB = "job"
    PIPELINE = "pipeline"

    def __str__(self) -> str:
        return str(self.value)
