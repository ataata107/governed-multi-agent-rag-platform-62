from enum import Enum


class ModelProvider(str, Enum):
    """LLM providers/models the router can dispatch a task to."""

    CLAUDE_OPUS = "claude-opus"
    CLAUDE_SONNET = "claude-sonnet"
    CLAUDE_HAIKU = "claude-haiku"
    OSS_LOCAL = "oss-local"
