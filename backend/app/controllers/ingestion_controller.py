from fastapi import APIRouter, Depends

from app.config.dependencies import get_ingestion_service
from app.models.document import Document
from app.services.ingestion_service import IngestionService

router = APIRouter()


@router.post("/documents")
def ingest_document(
    document: Document,
    ingestion_service: IngestionService = Depends(get_ingestion_service),
) -> dict:
    chunks = ingestion_service.ingest_document(document)
    return {
        "document_id": document.id,
        "chunk_count": len(chunks),
        "chunk_ids": [chunk.id for chunk in chunks],
    }
