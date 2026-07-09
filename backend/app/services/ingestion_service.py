import uuid

from app.models.document import Chunk, Document
from app.repositories.vector_store_repository import VectorStoreRepository
from app.services.embedding_service import EmbeddingService
from app.utils.chunking import chunk_text


class IngestionService:
    """Turns a source document into embedded, retrievable chunks."""

    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStoreRepository):
        self._embedding_service = embedding_service
        self._vector_store = vector_store

    def ingest_document(self, document: Document) -> list[Chunk]:
        chunks = [
            Chunk(
                id=str(uuid.uuid4()),
                document_id=document.id,
                text=chunk_text_value,
                embedding=self._embedding_service.embed(chunk_text_value),
            )
            for chunk_text_value in chunk_text(document.text)
        ]
        self._vector_store.add_chunks(chunks)
        return chunks
