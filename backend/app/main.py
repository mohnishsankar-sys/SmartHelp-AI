from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .db import init_db, list_tickets, update_ticket
from .schemas import ChatRequest, EscalateRequest
from .rag import extract_text, add_document, answer_question
from .classifier import load_models, create_escalated_ticket

app = FastAPI(title="SmartHelp AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()
    load_models()

@app.get("/api/health")
def health():
    return {"status":"ok","service":"SmartHelp AI"}

@app.post("/api/chat")
def chat(request: ChatRequest):
    try:
        result = answer_question(request.message, request.history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/escalate")
def escalate(request: EscalateRequest):
    try:
        return create_escalated_ticket(request.conversation, request.student_name or "",
            request.student_email or "", request.category, request.priority)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tickets")
def tickets():
    return list_tickets()

@app.patch("/api/tickets/{ticket_id}")
def change_status(ticket_id: int, payload: dict):
    status = payload.get("status")
    if status not in ["Open","In Progress","Resolved","Closed"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    update_ticket(ticket_id, status)
    return {"updated":True}

@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    try:
        content = await file.read()
        text = extract_text(file.filename or "document.txt", content)
        count = add_document(file.filename or "document", text)
        return {"filename":file.filename,"chunks_added":count}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
