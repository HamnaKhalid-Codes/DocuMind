
import hashlib
from pathlib import Path

from backend.rag_components import create_embeddings, create_vector_store, process_document


UPLOAD_DIR = Path("uploaded_documents")
UPLOAD_DIR.mkdir(exist_ok=True)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}


def process_uploaded_document(file_content: bytes, filename: str):

    # 1. Validate file extension
    original_name = Path(filename).name
    extension = Path(original_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file type.")

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    # 2. Calculate SHA-256 hash
    file_hash = hashlib.sha256(file_content).hexdigest()

    # 3. Check ChromaDB for an existing document
    vector_store = create_vector_store(create_embeddings())

    existing_metadata = (
        vector_store.get(include=["metadatas"]).get("metadatas") or []
    )

    already_indexed = any(
        metadata and (
            metadata.get("storage_id", "").startswith(f"{file_hash}_")
            or metadata.get("source_hash") == file_hash
        )
        for metadata in existing_metadata
    )

    if already_indexed:
        return {
            "status": "duplicate",
            "filename": original_name,
            "message": "This document has already been indexed."
        }

    # 4. Save the document
    file_path = UPLOAD_DIR / f"{file_hash}_{original_name}"
    file_path.write_bytes(file_content)

    # 5. Index using the existing RAG component
    try:
        chunk_count = process_document(
            str(file_path),
            display_name=original_name,
            source_hash=file_hash
        )

        return {
            "status": "success",
            "filename": original_name,
            "chunks": chunk_count,
            "message": "Document indexed successfully."
        }

    except Exception:
        file_path.unlink(missing_ok=True)
        raise
