from enum import Enum


class AgentBuilderCatalogSkillsItemKind(str, Enum):
    GENERAL = "general"
    WORKFLOW = "workflow"

    def __str__(self) -> str:
        return str(self.value)
