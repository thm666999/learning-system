from pydantic import BaseModel
from typing import Optional, Any


class ChatRequest(BaseModel):
    student_id: int
    message: str
    session_history: list = []


class ChatResponse(BaseModel):
    reply: str
    profile: Optional[dict] = None
    profile_updated: bool = False


class GenerateRequest(BaseModel):
    student_id: int
    subject: str
    resource_types: list[str] = ["document", "quiz", "mindmap", "multimodal", "reading"]


class GenerateResponse(BaseModel):
    task_id: str
    status: str = "processing"


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: int = 0
    resources: list[dict] = []


class PathPlanRequest(BaseModel):
    student_id: int
    subject: str


class TutorRequest(BaseModel):
    student_id: int
    question: str
    context: Optional[str] = None


class TutorResponse(BaseModel):
    answer: str
    image_url: Optional[str] = None


class EvaluateRequest(BaseModel):
    student_id: int


class RecommendResponse(BaseModel):
    learning_path: Optional[dict] = None
    resources: list[dict] = []
    profile: Optional[dict] = None
