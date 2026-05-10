import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Student, StudentProfile, LearningPath, Resource
from schemas import PathPlanRequest, RecommendResponse
from llm import chat_llm

router = APIRouter()


@router.post("/path/plan")
async def plan_learning_path(req: PathPlanRequest, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(
        StudentProfile.student_id == req.student_id
    ).order_by(StudentProfile.id.desc()).first()

    profile_data = json.loads(profile.profile_data) if profile else {}
    profile_str = json.dumps(profile_data, ensure_ascii=False)

    resources = db.query(Resource).filter(
        Resource.student_id == req.student_id,
        Resource.subject == req.subject,
    ).all()

    resources_summary = []
    for r in resources[:10]:
        resources_summary.append({"id": r.id, "type": r.resource_type, "title": r.title})

    prompt = f"""根据学生画像和现有资源库，规划个性化的学习路径。

学生画像：
{profile_str}

学习主题：{req.subject}

现有资源：
{json.dumps(resources_summary, ensure_ascii=False)}

请输出JSON格式的学习路径（纯JSON数组，不要其他文字），每一步包含：
- step: 步骤序号
- title: 步骤标题
- type: 资源类型（document/quiz/mindmap/multimodal/reading）
- duration_min: 预计学习时长（分钟）
- description: 步骤描述

要求：
1. 根据画像中的"知识基础"调整起点
2. 根据"学习节奏"调整每步时长
3. 根据"认知风格"优先推荐适合的资源类型
4. 输出5-8个步骤"""

    result = await chat_llm(prompt, system="你是一个专业的个性化学习路径规划专家。", max_tokens=2000, temperature=0.5)

    result = result.strip()
    if result.startswith("```json"):
        result = result[7:]
    if result.startswith("```"):
        result = result[3:]
    if result.endswith("```"):
        result = result[:-3]
    result = result.strip()

    try:
        path_steps = json.loads(result)
    except json.JSONDecodeError:
        path_steps = [
            {"step": 1, "title": f"了解{req.subject}基础概念", "type": "document", "duration_min": 45, "description": "学习基础概念"},
            {"step": 2, "title": "基础练习", "type": "quiz", "duration_min": 30, "description": "巩固基础"},
            {"step": 3, "title": "知识梳理", "type": "mindmap", "duration_min": 20, "description": "构建知识框架"},
            {"step": 4, "title": "拓展阅读", "type": "reading", "duration_min": 40, "description": "深入了解"},
            {"step": 5, "title": "实践项目", "type": "multimodal", "duration_min": 60, "description": "动手实践"},
        ]

    existing = db.query(LearningPath).filter(
        LearningPath.student_id == req.student_id
    ).order_by(LearningPath.id.desc()).first()

    new_path = LearningPath(
        student_id=req.student_id,
        path_data=json.dumps({"subject": req.subject, "steps": path_steps}, ensure_ascii=False),
    )
    db.add(new_path)
    db.commit()

    return {"path_id": new_path.id, "subject": req.subject, "steps": path_steps}


@router.get("/path/{student_id}")
async def get_learning_path(student_id: int, db: Session = Depends(get_db)):
    path = db.query(LearningPath).filter(
        LearningPath.student_id == student_id
    ).order_by(LearningPath.id.desc()).first()

    if path:
        data = json.loads(path.path_data)
        return {"id": path.id, **data, "created_at": path.created_at.isoformat() if path.created_at else ""}
    return {"steps": []}


@router.get("/push/recommend/{student_id}", response_model=RecommendResponse)
async def get_recommendations(student_id: int, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(
        StudentProfile.student_id == student_id
    ).order_by(StudentProfile.id.desc()).first()
    profile_data = json.loads(profile.profile_data) if profile else {}

    path = db.query(LearningPath).filter(
        LearningPath.student_id == student_id
    ).order_by(LearningPath.id.desc()).first()
    path_data = json.loads(path.path_data) if path else {"steps": []}

    resources = db.query(Resource).filter(
        Resource.student_id == student_id
    ).order_by(Resource.id.desc()).limit(20).all()

    resource_list = []
    for r in resources:
        try:
            content = json.loads(r.content) if isinstance(r.content, str) else r.content
        except (json.JSONDecodeError, TypeError):
            content = r.content
        resource_list.append({
            "id": r.id,
            "type": r.resource_type,
            "title": r.title,
            "content": content,
            "subject": r.subject,
            "created_at": r.created_at.isoformat() if r.created_at else "",
        })

    return RecommendResponse(
        learning_path=path_data if path_data.get("steps") else None,
        resources=resource_list,
        profile=profile_data,
    )
