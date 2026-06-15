import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.document_manager import DEFAULT_DOC_ID, ingest_pdf_file

VECTOR_STORE_DIR = "vector_store"
DEFAULT_PDF = "data/Power BI User Guidelines.pdf"


def build_vector_store():
    if not os.path.exists(DEFAULT_PDF):
        print(f"Error: Please place your PDF file at '{DEFAULT_PDF}' first.")
        return

    print("Step 1: Loading PDF Document...")
    print("Step 2: Splitting text into semantic chunks...")
    print("Step 3: Generating embeddings and building ChromaDB...")

    doc_id, chunk_count = ingest_pdf_file(DEFAULT_PDF, doc_id=DEFAULT_DOC_ID)

    print(f"Generated {chunk_count} chunks from the document.")
    print(
        f"Success! Vector database created in '{VECTOR_STORE_DIR}/' "
        f"(doc_id: {doc_id})."
    )


if __name__ == "__main__":
    build_vector_store()
