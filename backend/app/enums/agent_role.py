from enum import Enum


class AgentRole(str, Enum):
    """Roles in the multi-agent RAG graph, executed in order."""

    RETRIEVER = "retriever"
    EVIDENCE_CRITIC = "evidence_critic"
    SYNTHESIZER = "synthesizer"
