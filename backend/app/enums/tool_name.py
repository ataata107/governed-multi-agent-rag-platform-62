from enum import Enum


class ToolName(str, Enum):
    """Tools an agent may request, each gated by the governance layer."""

    VECTOR_SEARCH = "vector_search"
    WEB_FETCH = "web_fetch"
