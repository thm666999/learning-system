import json
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import StudentProfile, Resource
from schemas import GenerateRequest, GenerateResponse, TaskStatusResponse
from agents.orchestrator import generate_resources

router = APIRouter()
task_store: dict = {}


@router.post("/agents/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest, db: Session = Depends(get_db)):
    task_id = str(uuid.uuid4())

    profile = db.query(StudentProfile).filter(
        StudentProfile.student_id == req.student_id
    ).order_by(StudentProfile.id.desc()).first()

    profile_data = json.loads(profile.profile_data) if profile else {}

    task_store[task_id] = {"status": "processing", "progress": 0, "resources": []}

    import asyncio
    asyncio.create_task(generate_resources(
        subject=req.subject,
        resource_types=req.resource_types,
        profile=profile_data,
        task_id=task_id,
        task_store=task_store,
    ))

    return GenerateResponse(task_id=task_id, status="processing")


@router.get("/agents/task/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    task = task_store.get(task_id, {"status": "not_found", "progress": 0, "resources": []})
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        progress=task["progress"],
        resources=task.get("resources", []),
    )


@router.get("/resources/{student_id}")
async def get_resources(student_id: int, resource_type: str = "", db: Session = Depends(get_db)):
    query = db.query(Resource).filter(Resource.student_id == student_id)
    if resource_type:
        query = query.filter(Resource.resource_type == resource_type)
    resources = query.order_by(Resource.id.desc()).limit(50).all()

    result = []
    for r in resources:
        result.append({
            "id": r.id,
            "type": r.resource_type,
            "title": r.title,
            "content": json.loads(r.content) if r.content else {},
            "subject": r.subject,
            "created_at": r.created_at.isoformat() if r.created_at else "",
        })
    return {"resources": result}
