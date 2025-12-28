from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from app.services import document, rag, router, guardrails
from app.models.api import QuestionRequest, AnswerResponse, UploadResponse
from app.core.config import settings

app = FastAPI(title="Basic RAG Q&A System", version="1.0.0")

# Mount Static Files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF file to be indexed.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    try:
        chunks = await document.process_pdf(file)
        await rag.add_documents_to_index(chunks)
        return UploadResponse(message="File processed successfully", chunks=len(chunks))
    except Exception as e:
        # In prod, log this error
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question. The Router will decide whether to use RAG, Calculator, or Clock.
    Protected by Native Guardrails.
    """
    try:
        # 1. Native Guardrails Check
        safety_check = await guardrails.check_safety(request.question)
        if not safety_check["allowed"]:
            return AnswerResponse(
                answer=safety_check["reason"],
                sources=["Safety Policy"]
            )

        # 2. Use the Agentic Router to decide what to do
        response = await router.route_and_execute(request.question)
        return AnswerResponse(**response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")
