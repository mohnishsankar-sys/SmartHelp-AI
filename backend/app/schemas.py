from pydantic import BaseModel, Field
from typing import List, Optional

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=5000)
    history: List[ChatMessage] = []
    student_name: Optional[str] = ""
    student_email: Optional[str] = ""

class EscalateRequest(BaseModel):
    conversation: str
    student_name: Optional[str] = ""
    student_email: Optional[str] = ""
    category: Optional[str] = None
    priority: Optional[str] = None
