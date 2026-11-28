
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from pathlib import Path

from backend.document_service import process_uploaded_document
from backend.rag_pipeline import ask_question


app = FastAPI(title="DocuMind API")


# ======================================
# 1. FRONTEND
# ======================================

UI_DIR = Path("ui")

app.mount(
    "/static",
    StaticFiles(directory=UI_DIR),
    name="static"
)


@app.get("/")
async def serve_frontend():
    return FileResponse(UI_DIR / "index.html")


# ======================================
# 2. DOCUMENT UPLOAD API
# ======================================

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    try:
        content = await file.read()

        result = process_uploaded_document(
            file_content=content,
            filename=file.filename or ""
        )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# ======================================
# 3. CHAT API
# ======================================

class ChatRequest(BaseModel):
    question: str
    chat_history: str = ""


@app.post("/chat")
async def chat(request: ChatRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        answer = ask_question(
            question=request.question,
            chat_history=request.chat_history
        )

        return {
            "answer": answer
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
