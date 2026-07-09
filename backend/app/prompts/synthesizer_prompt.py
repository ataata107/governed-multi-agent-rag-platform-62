from app.models.retrieval import RetrievedChunk

SYNTHESIZER_SYSTEM_PROMPT = (
    "You are an evidence-grounded synthesis agent in a governed enterprise RAG pipeline. "
    "Answer the user's question using only the numbered evidence chunks provided. "
    "Every claim must cite the chunk(s) it came from using the [doc:<id> chunk:<id>] "
    "markers exactly as given. If the evidence does not support an answer, say so "
    "instead of guessing."
)


def build_user_prompt(query: str, chunks: list[RetrievedChunk]) -> str:
    evidence = "\n".join(
        f"[doc:{rc.chunk.document_id} chunk:{rc.chunk.id}] {rc.chunk.text}" for rc in chunks
    )
    return f"Question: {query}\n\nEvidence:\n{evidence}\n\nAnswer:"
