
# DocuMind
### Turn your documents into answers.

**An AI-powered document intelligence platform that transforms multiple documents into a searchable knowledge assistant.**

DocuMind allows users to upload documents, ask questions in natural language, and receive contextual answers grounded in their files.

**[View Repository](https://github.com/YOUR_USERNAME/DocuMind)**

---

## Application Preview
## Application Preview

DocuMind provides a clean interface for uploading documents and interacting with your knowledge base through natural-language conversations.

### Dashboard

![DocuMind Dashboard](assets/documind-dashboard.PNG)

### Document Upload

Upload multiple documents and build your searchable knowledge base.

![DocuMind Document Upload](assets/upload doc.PNG)

### Conversational Interface

Ask questions and receive context-grounded responses from your uploaded documents.

![DocuMind Chat Interface](assets/chat-interface.PNG)

---

## Key Features

- **Multi-document support:** Upload PDF, DOCX, TXT and CSV files.
- **Semantic search:** Retrieve relevant information based on meaning.
- **Conversational RAG:** Understand follow-up questions using chat history.
- **Reranking:** Improve the relevance of retrieved document chunks.
- **Context-grounded generation:** Generate answers using retrieved document content.
- **Source identification:** Identify the documents supporting an answer.
- **Duplicate detection:** Use SHA-256 hashing to avoid indexing identical documents.
- **Local AI processing:** Run embedding and language models through Ollama.
- **LLM evaluation:** Assess answer faithfulness, relevance and correctness.

## Architecture

DocuMind separates the frontend, API layer, application services and RAG engine.

```mermaid
flowchart TD
    U[User] <--> UI[HTML / CSS / JavaScript]
    UI <--> API[FastAPI - app.py]

    API --> DS[Document Service]
    DS --> RC[rag_components.py]

    API --> RP[rag_pipeline.py]
    RP --> RC

    RC --> CH[ChromaDB]
    RP --> LLM[Ollama - Qwen]
    RC --> EMB[Ollama - Nomic Embeddings]
```

### RAG Workflow

1. **Document ingestion:** Extract text from uploaded files.
2. **Chunking:** Divide documents into smaller, overlapping chunks.
3. **Embedding:** Convert chunks into numerical vectors.
4. **Storage:** Store vectors and metadata in ChromaDB.
5. **Retrieval:** Retrieve relevant chunks using semantic similarity.
6. **Reranking:** Reorder retrieved chunks by relevance.
7. **Generation:** Generate answers using the retrieved context.

## Technology Stack

| Technology | Purpose |
|---|---|
| HTML, CSS, JavaScript | Frontend |
| FastAPI | Backend API |
| Python | Application development |
| LangChain | RAG orchestration |
| ChromaDB | Vector database |
| Ollama | Local model execution |
| Nomic Embed Text | Text embeddings |
| Qwen 3.5 4B | Answer generation |
| FlashRank | Document reranking |
| UV | Dependency management |

## Project Structure

```text
DocuMind/
│
├── assets/
│   ├── chat-interface.png
│   ├── document-upload.png
│   └── chat-response.png
│
├── ui/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── backend/
│   ├── __init__.py
│   ├── document_service.py
│   ├── rag_components.py
│   └── rag_pipeline.py
│
├── evals/
│   ├── evaluation.py
│   ├── evaluation_dataset.json
│   └── run_evaluation.py
│
├── sample_documents/
├── uploaded_documents/
├── chroma_db/
│
├── app.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Run Locally

### Prerequisites

- Python 3.14
- Ollama
- UV package manager

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/DocuMind.git
cd DocuMind
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Download the required models

```bash
ollama pull qwen3.5:4b
ollama pull nomic-embed-text:latest
```

Ensure Ollama is running.

### 4. Start the application

```bash
uv run uvicorn app:app --reload
```

Open `http://127.0.0.1:8000` in your browser.

### 5. Run evaluation

```bash
uv run python -m evals.run_evaluation
```

## Evaluation

DocuMind includes an LLM-as-a-Judge evaluation framework.

| Metric | Purpose |
|---|---|
| Faithfulness | Measures support from retrieved context |
| Answer Relevance | Measures relevance to the question |
| Answer Correctness | Measures alignment with reference answers |

The current evaluation dataset contains 12 questions. The evaluator uses a Qwen model, so independent evaluation and human review remain important future improvements.

## Future Improvements

- Hybrid search combining semantic and keyword retrieval.
- Page-level and passage-level citations.
- Retrieval metrics such as Precision@K, Recall@K and MRR.
- Baseline versus reranking evaluation.
- Improved document management.
- Independent LLM evaluation.
- Optional cloud-based LLM integration.

## Vision

DocuMind aims to make document knowledge accessible through natural-language conversations.

**Your documents. One intelligent knowledge assistant.**