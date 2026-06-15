import hashlib
import os
import tempfile
from typing import Optional

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

VECTOR_STORE_DIR = "vector_store"
DEFAULT_DOC_ID = "power_bi_guidelines"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def _get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def _file_hash(content: bytes) -> str:
    return hashlib.md5(content).hexdigest()[:12]


def ingest_pdf_bytes(
    pdf_bytes: bytes,
    filename: str,
    doc_id: Optional[str] = None,
) -> tuple[str, int]:
    """Ingest a PDF from bytes into the vector store. Returns (doc_id, chunk_count)."""
    doc_id = doc_id or f"upload_{_file_hash(pdf_bytes)}"

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(pdf_bytes)
        tmp_path = tmp.name

    try:
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()

        for doc in documents:
            doc.metadata["source"] = filename
            doc.metadata["doc_id"] = doc_id
            if "page" not in doc.metadata:
                doc.metadata["page"] = 0

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
        )
        chunks = splitter.split_documents(documents)

        embeddings = _get_embeddings()

        if os.path.exists(VECTOR_STORE_DIR):
            vector_db = Chroma(
                persist_directory=VECTOR_STORE_DIR, embedding_function=embeddings
            )
            existing = vector_db.get(where={"doc_id": doc_id})
            if existing and existing.get("ids"):
                vector_db.delete(where={"doc_id": doc_id})
            vector_db.add_documents(chunks)
        else:
            Chroma.from_documents(
                documents=chunks,
                embedding=embeddings,
                persist_directory=VECTOR_STORE_DIR,
            )

        return doc_id, len(chunks)
    finally:
        os.unlink(tmp_path)


def ingest_pdf_file(pdf_path: str, doc_id: Optional[str] = None) -> tuple[str, int]:
    """Ingest a PDF from a file path into the vector store."""
    filename = os.path.basename(pdf_path)
    doc_id = doc_id or DEFAULT_DOC_ID

    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    for doc in documents:
        doc.metadata["source"] = filename
        doc.metadata["doc_id"] = doc_id
        if "page" not in doc.metadata:
            doc.metadata["page"] = 0

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(documents)

    embeddings = _get_embeddings()

    if os.path.exists(VECTOR_STORE_DIR):
        vector_db = Chroma(
            persist_directory=VECTOR_STORE_DIR, embedding_function=embeddings
        )
        existing = vector_db.get(where={"doc_id": doc_id})
        if existing and existing.get("ids"):
            vector_db.delete(where={"doc_id": doc_id})
        vector_db.add_documents(chunks)
    else:
        Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=VECTOR_STORE_DIR,
        )

    return doc_id, len(chunks)


def list_documents() -> list[dict]:
    """Return metadata for all ingested documents."""
    if not os.path.exists(VECTOR_STORE_DIR):
        return []

    embeddings = _get_embeddings()
    vector_db = Chroma(
        persist_directory=VECTOR_STORE_DIR, embedding_function=embeddings
    )

    results = vector_db.get(include=["metadatas"])
    if not results or not results.get("metadatas"):
        return []

    seen: dict[str, dict] = {}
    for meta in results["metadatas"]:
        doc_id = meta.get("doc_id", "unknown")
        if doc_id not in seen:
            seen[doc_id] = {
                "doc_id": doc_id,
                "source": meta.get("source", "Unknown"),
            }
    return list(seen.values())
