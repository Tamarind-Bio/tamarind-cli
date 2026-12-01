from enum import Enum


class WebhookWithSecretEventsItem(str, Enum):
    BATCH_COMPLETED = "batch.completed"
    BATCH_STOPPED = "batch.stopped"
    JOB_COMPLETED = "job.completed"
    JOB_CREATED = "job.created"
    JOB_RUNNING = "job.running"
    JOB_STOPPED = "job.stopped"
    PIPELINE_RUN_COMPLETED = "pipeline.run.completed"
    PIPELINE_RUN_PARTIAL = "pipeline.run.partial"
    PIPELINE_RUN_STOPPED = "pipeline.run.stopped"

    def __str__(self) -> str:
        return str(self.value)
