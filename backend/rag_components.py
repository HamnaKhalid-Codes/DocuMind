
from pathlib import Path
import re

import pandas as pd
from docx import Document
from pypdf import PdfReader

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma


# 1. Document ingestion

def load_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    pages = []

    for page in reader.pages:
        text = page.extract_text(extraction_mode="layout")
        if text:
            pages.append(text)

    return "\n".join(pages)


def load_docx(file_path: str) -> str:
    document = Document(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    tables = []
    for table in document.tables:
        for row in table.rows:
            tables.append(" | ".join(cell.text for cell in row.cells))

    return "\n".join(paragraphs + tables)


def load_txt(file_path: str) -> str:
    return Path(file_path).read_text(encoding="utf-8")


def load_csv(file_path: str) -> str:
    dataframe = pd.read_csv(file_path, encoding="utf-8-sig")

    if dataframe.empty:
        return ""

    return dataframe.to_string(index=False)


def load_document(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()

    loaders = {
        ".pdf": load_pdf,
        ".docx": load_docx,
        ".txt": load_txt,
        ".csv": load_csv,
    }

    if extension not in loaders:
        raise ValueError(f"Unsupported file type: {extension}")

    return loaders[extension](file_path)


# 2. Document chunking

def split_text(
    text: str,
    chunk_size: int = 600,
    chunk_overlap: int = 100,
) -> list[str]:
    """
    Split text into chunks.

    For documents containing numbered RAG architecture headings, first
    separate the document into architecture sections. This keeps one
    architecture's content together and prevents a chunk from combining
    the end of one architecture with the beginning of another.

    For documents without those headings, use normal recursive chunking.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
    )

    # Match headings such as:
    # 1. Standard RAG
    # 2. Agentic RAG
    # 3. RAG with Memory
    # 10. XAI RAG (Explainable AI RAG)
    architecture_heading = re.compile(
    r"(?im)^\s*\d{1,2}\.\s+.*\bRAG\b.*$"
    )

    headings = list(architecture_heading.finditer(text))

    # Use section-aware chunking only when multiple architecture headings exist.
    if len(headings) < 2:
        return splitter.split_text(text)

    sections = []

    # Keep introductory text before the first architecture heading.
    if text[:headings[0].start()].strip():
        sections.append(text[:headings[0].start()].strip())

    # Separate each architecture section.
    for index, heading in enumerate(headings):
        section_start = heading.start()

        section_end = (
            headings[index + 1].start()
            if index + 1 < len(headings)
            else len(text)
        )

        section = text[section_start:section_end].strip()

        if section:
            sections.append(section)

    chunks = []

    # Split each architecture section independently.
    for section in sections:
        chunks.extend(splitter.split_text(section))

    return chunks


# 3. Embedding model

def create_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(
        model="nomic-embed-text:latest",
    )


# 4. Vector store

def create_vector_store(
    embeddings: OllamaEmbeddings,
    persist_directory: str = "chroma_db",
) -> Chroma:

    return Chroma(
        collection_name="rag_documents",
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )


# 5. Document retrieval
def retrieve_documents(
    vector_store: Chroma,
    question: str,
    k: int = 4,
) -> list:

    results = vector_store.similarity_search_with_score(
        question,
        k=k,
    )

    return [
        document
        for document, score in results
    ]


# 6. Document processing and indexing

def process_document(
    file_path: str,
    display_name: str | None = None,
    source_hash: str | None = None,
) -> int:

    # Load document
    text = load_document(file_path)

    if not text.strip():
        raise ValueError("No text could be extracted from the document.")

    # Split document into chunks
    chunks = split_text(text)

    if not chunks:
        raise ValueError("No chunks could be created from the document.")

    # Initialize embeddings and vector store
    embeddings = create_embeddings()
    vector_store = create_vector_store(embeddings)

    # Identify source document
    source = display_name or Path(file_path).name
    storage_id = Path(file_path).name

    # Remove existing chunks for this stored file
    vector_store.delete(
        where={"storage_id": storage_id}
    )

    # Store new chunks
    vector_store.add_texts(
        texts=chunks,
        metadatas=[
            {   "source_hash": source_hash or "",
                "source": source,
                "storage_id": storage_id,
                "chunk": i,
            }
            for i in range(len(chunks))
        ],
        ids=[
            f"{storage_id}_chunk_{i}"
            for i in range(len(chunks))
        ],
    )

    # Return the number of indexed chunks to Streamlit
    return len(chunks)
