import hashlib
import math
import re
from abc import ABC, abstractmethod

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


class EmbeddingService(ABC):
    """Abstraction over text-to-vector embedding, so the vector provider is swappable."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        raise NotImplementedError


class HashingEmbeddingService(EmbeddingService):
    """Deterministic bag-of-words hashing embedding.

    Requires no external API or model weights, which keeps this portfolio project
    runnable offline. It implements the same EmbeddingService interface a real
    provider (e.g. Bedrock or an Anthropic-compatible embedding endpoint) would,
    so the retrieval pipeline is unaffected by which implementation is wired in.
    """

    def __init__(self, dimensions: int = 256):
        self.dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        tokens = _TOKEN_PATTERN.findall(text.lower())
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            bucket = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[bucket] += sign

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]
