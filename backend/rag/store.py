"""
RAG vector store for Lina's character knowledge.

Uses ChromaDB (in-memory) with Ollama embeddings to store
and retrieve relevant lore based on user queries.
"""

import logging

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

import config
from rag.lina_lore import LINA_DOCUMENTS

logger = logging.getLogger(__name__)

_store: Chroma | None = None


def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(
        model=config.MODEL_NAME,
        base_url=config.OLLAMA_BASE_URL,
    )


def init_store() -> Chroma:
    """Initialize the vector store with Lina's lore documents."""
    global _store
    if _store is not None:
        return _store

    logger.info("Initializing Lina RAG vector store...")

    embeddings = get_embeddings()

    documents = [
        Document(
            page_content=doc["content"],
            metadata=doc["metadata"],
        )
        for doc in LINA_DOCUMENTS
    ]

    _store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name="lina_lore",
    )

    logger.info("Vector store initialized with %d documents.", len(documents))
    return _store


def retrieve(query: str, k: int = 3) -> list[Document]:
    """Retrieve the most relevant lore documents for a query."""
    store = init_store()
    return store.similarity_search(query, k=k)


def retrieve_as_text(query: str, k: int = 3) -> str:
    """Retrieve relevant lore and return as a single context string."""
    docs = retrieve(query, k=k)
    return "\n\n".join(doc.page_content for doc in docs)
