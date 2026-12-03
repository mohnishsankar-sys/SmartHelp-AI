from pathlib import Path
import joblib
from .db import create_ticket

MODEL_DIR = Path(__file__).resolve().parents[1] / "models"
DEPARTMENTS = {
 "IT Support":"IT Support Department",
 "Fees & Accounts":"Fees & Accounts Department",
 "Academics":"Academic Department",
 "Administration":"Administration Office",
 "Student Portal":"Student Portal Support"
}
_category = None
_priority = None

def load_models():
    global _category, _priority
    c, p = MODEL_DIR/"category_model.joblib", MODEL_DIR/"priority_model.joblib"
    if c.exists(): _category = joblib.load(c)
    if p.exists(): _priority = joblib.load(p)

def predict(text):
    category, priority = "Administration", "Medium"
    if _category:
        category = _category.predict([text])[0]
    if _priority:
        priority = _priority.predict([text])[0]
    return category, priority

def create_escalated_ticket(conversation, student_name="", student_email="", category=None, priority=None):
    predicted_category, predicted_priority = predict(conversation)
    category = category or predicted_category
    priority = priority or predicted_priority
    department = DEPARTMENTS.get(category, "Administration Office")
    import secrets
    code = "SHA-" + secrets.token_hex(3).upper()
    create_ticket({"ticket_code":code,"student_name":student_name,"student_email":student_email,
                   "conversation":conversation,"category":category,"priority":priority,"department":department})
    return {"ticket_code":code,"category":category,"priority":priority,"department":department,"status":"Open"}
