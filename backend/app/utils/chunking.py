DEFAULT_CHUNK_SIZE_WORDS = 120
DEFAULT_CHUNK_OVERLAP_WORDS = 20


def chunk_text(
    text: str,
    chunk_size_words: int = DEFAULT_CHUNK_SIZE_WORDS,
    overlap_words: int = DEFAULT_CHUNK_OVERLAP_WORDS,
) -> list[str]:
    """Split text into overlapping, word-bounded chunks for retrieval indexing."""
    words = text.split()
    if not words:
        return []

    stride = chunk_size_words - overlap_words
    if stride <= 0:
        raise ValueError("chunk_size_words must be greater than overlap_words")

    chunks = []
    for start in range(0, len(words), stride):
        chunk_words = words[start : start + chunk_size_words]
        chunks.append(" ".join(chunk_words))
        if start + chunk_size_words >= len(words):
            break
    return chunks
