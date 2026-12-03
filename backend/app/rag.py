import os
import chromadb
from openai import OpenAI
from pypdf import PdfReader
from docx import Document
from .config import OPENAI_API_KEY, EMBEDDING_MODEL, CHROMA_PATH, RETRIEVAL_DISTANCE_THRESHOLD

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
chroma = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma.get_or_create_collection("college_helpdesk")

def extract_text(filename, content):
    ext = os.path.splitext(filename.lower())[1]
    if ext == ".pdf":
        import io
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    if ext == ".docx":
        import io
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)
    if ext in (".txt", ".md"):
        return content.decode("utf-8", errors="ignore")
    raise ValueError("Only PDF, DOCX, TXT and MD files are supported.")

def chunks(text, size=900, overlap=150):
    clean = " ".join(text.split())
    return [clean[i:i+size] for i in range(0, len(clean), size-overlap) if clean[i:i+size].strip()]

def embed(texts):
    if not client:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to backend/.env.")
    result = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [x.embedding for x in result.data]

def add_document(filename, text):
    parts = chunks(text)
    if not parts:
        raise ValueError("No readable text found in this document.")
    vectors = embed(parts)
    ids = [f"{filename}-{i}" for i in range(len(parts))]
    collection.upsert(ids=ids, documents=parts, embeddings=vectors,
                      metadatas=[{"source": filename} for _ in parts])
    return len(parts)

def retrieve(question, top_k=4):
    if collection.count() == 0:
        return [], None
    vector = embed([question])[0]
    result = collection.query(query_embeddings=[vector], n_results=min(top_k, collection.count()),
                              include=["documents", "metadatas", "distances"])
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]
    refs = [{"text": d, "source": m.get("source", "Knowledge base")} for d,m in zip(docs,metas)]
    best = distances[0] if distances else None
    return refs, best

def answer_question(question, history):
    if not client:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to backend/.env.")
    refs, best_distance = retrieve(question)
    if not refs or best_distance is None or best_distance > RETRIEVAL_DISTANCE_THRESHOLD:
        return {"answer": "I couldn't find reliable information about this in the helpdesk knowledge base. I can forward your issue to the appropriate department.", "sources": [], "needs_escalation": True}
    context = "\n\n".join(f"Source: {r['source']}\n{r['text']}" for r in refs)
    messages = [{"role":"system","content":(
        "You are SmartHelp AI, a college helpdesk assistant. Answer only using the supplied context. "
        "If the context does not contain the answer, say you cannot confirm it and recommend escalation. "
        "Never invent fee/payment status, deadlines, policies, or contact details. Be concise and helpful.\n\n"
        f"KNOWLEDGE BASE CONTEXT:\n{context}"
    )}]
    for item in history[-8:]:
        if item.role in ("user","assistant"):
            messages.append({"role":item.role,"content":item.content[:3000]})
    messages.append({"role":"user","content":question})
    response = client.chat.completions.create(model=__import__("app.config",fromlist=["CHAT_MODEL"]).CHAT_MODEL,
        messages=messages, temperature=0.2)
    return {"answer": response.choices[0].message.content or "I couldn't generate an answer.", 
            "sources": list(dict.fromkeys(r["source"] for r in refs)), "needs_escalation": False}
