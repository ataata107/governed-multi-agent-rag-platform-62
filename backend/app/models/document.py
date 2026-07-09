from pydantic import BaseModel, Field


class Chunk(BaseModel):
    """A retrievable unit of text produced by ingesting a document."""

    id: str
    document_id: str
    text: str
    embedding: list[float] = Field(default_factory=list)


class Document(BaseModel):
    """A source document ingested into the knowledge base."""

    id: str
    title: str
    text: str
