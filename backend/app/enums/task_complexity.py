from enum import Enum


class TaskComplexity(str, Enum):
    """Estimated complexity of an agent step, used by the model router."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
