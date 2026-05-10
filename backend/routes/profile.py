import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Student, StudentProfile
from schemas import ChatRequest, ChatResponse
from llm import chat_llm

router = APIRouter()

PROFILE_SYSTEM_PROMPT = """你是一个学习画像构建助手。你通过对话方式了解学生的学习情况，然后抽取6个维度的画像信息。

6个维度是：
1. 知识基础（初学/进阶/精通）
2. 认知风格（视觉型/听觉型/阅读型/动手型）
3. 易错点偏好（容易出错的知识类型）
4. 学习节奏（快/中/慢，每周可投入时间）
5. 兴趣领域（偏好的学习领域）
6. 学习时段活跃度（何时学习效率最高）

请用友好的语气与学生对话，每次问1-2个问题来了解上述维度。
收集足够信息后，输出JSON格式的画像（用 ===PROFILE_START=== 和 ===PROFILE_END=== 包裹）。
不要在初始消息中就输出画像，先要了解学生。"""


@router.post("/chat/build_profile", response_model=ChatResponse)
async def build_profile(req: ChatRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == req.student_id).first()
    if not student:
        student = Student(id=req.student_id, name="学生")
        db.add(student)
        db.commit()

    messages = [{"role": "system", "content": PROFILE_SYSTEM_PROMPT}]
    for msg in req.session_history:
        messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
    messages.append({"role": "user", "content": req.message})

    reply = await chat_llm(
        prompt=req.message,
        system=PROFILE_SYSTEM_PROMPT + "\n\n对话历史：" + json.dumps(req.session_history[-6:], ensure_ascii=False) if req.session_history else PROFILE_SYSTEM_PROMPT,
        max_tokens=1024,
        temperature=0.7,
    )

    profile_updated = False
    extracted_profile = None

    if "===PROFILE_START===" in reply and "===PROFILE_END===" in reply:
        profile_json = reply.split("===PROFILE_START===")[1].split("===PROFILE_END===")[0].strip()
        try:
            extracted_profile = json.loads(profile_json)
            existing = db.query(StudentProfile).filter(
                StudentProfile.student_id == req.student_id
            ).order_by(StudentProfile.id.desc()).first()

            if existing:
                existing.profile_data = json.dumps(extracted_profile, ensure_ascii=False)
            else:
                new_profile = StudentProfile(
                    student_id=req.student_id,
                    profile_data=json.dumps(extracted_profile, ensure_ascii=False)
                )
                db.add(new_profile)
            db.commit()
            profile_updated = True

            clean_reply = reply.split("===PROFILE_START===")[0].strip()
            if clean_reply:
                reply = clean_reply
            else:
                reply = "我已经了解了你的学习情况！已根据对话更新你的学习画像。"
        except json.JSONDecodeError:
            pass

    return ChatResponse(
        reply=reply,
        profile=extracted_profile,
        profile_updated=profile_updated,
    )


@router.get("/profile/{student_id}")
async def get_profile(student_id: int, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(
        StudentProfile.student_id == student_id
    ).order_by(StudentProfile.id.desc()).first()

    if profile:
        return {"profile": json.loads(profile.profile_data), "updated_at": profile.updated_at.isoformat() if profile.updated_at else None}
    return {"profile": {}, "updated_at": None}
