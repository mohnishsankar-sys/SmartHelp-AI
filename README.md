# SmartHelp AI — RAG-powered Smart Helpdesk

A new full-stack project that combines:
- React + Vite student/admin interface
- FastAPI backend
- OpenAI GPT responses and embeddings
- ChromaDB document retrieval
- Existing-style ML ticket classification (TF-IDF + Logistic Regression)
- SQLite ticket/conversation storage
- Automatic department escalation when RAG cannot answer or the student requests a human

## Requirements
- Python 3.10+
- Node.js 18+
- OpenAI API key

## 1. Backend setup (Windows PowerShell)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and add your OpenAI API key.

Prepare the demo classifier and knowledge base:

```powershell
python -m app.ml.train
python -m app.seed_knowledge
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

API runs at http://127.0.0.1:8000
Swagger docs: http://127.0.0.1:8000/docs

## 2. Frontend setup (open a second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open the URL shown by Vite (normally http://localhost:5173).

## 3. Add your own knowledge documents
Use the Admin > Knowledge Base section to upload PDF, DOCX, or TXT files.
The first time you upload documents, the backend creates a ChromaDB collection in `backend/chroma_db`.

Only upload documents you are allowed to use. Keep policies and contact details current.

## 4. How escalation works
A ticket is created when:
- the student clicks "Escalate to department";
- retrieval finds no sufficiently relevant document; or
- the AI response is marked as not resolved by the student.

The category classifier predicts a category and priority. A routing map assigns the responsible department. Low-confidence classifier predictions fall back to Administration for manual review.

## 5. Connect your old classifier
This project includes a clean training pipeline compatible with the categories from your previous Smart Helpdesk Ticket Classifier. If you already have your trained model files, copy them into:
`backend/models/category_model.joblib` and `backend/models/priority_model.joblib`.
The app loads those models if available; otherwise it uses the included baseline training output.

## Notes
- This is a development/demo project. Add login, role-based access, rate limiting, backups, and secure deployment before real institutional use.
- Never commit `.env`, API keys, student personal data, or real payment details.
- The app does not verify payments or make official decisions. It routes those cases to staff.
