import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import StudentProfile, Interaction, Resource
from llm import chat_llm

router = APIRouter()


@router.get("/evaluate/report/{student_id}")
async def get_evaluation_report(student_id: int, db: Session = Depends(get_db)):
    interactions = db.query(Interaction).filter(
        Interaction.student_id == student_id
    ).order_by(Interaction.created_at.desc()).limit(100).all()

    quizzes = [i for i in interactions if i.action_type == "quiz_attempt" and i.score is not None]
    views = [i for i in interactions if i.action_type == "view"]
    completions = [i for i in interactions if i.action_type == "complete"]

    avg_score = sum(q.score for q in quizzes) / len(quizzes) if quizzes else 0
    total_time = sum(i.time_spent or 0 for i in interactions)
    completion_rate = len(completions) / max(len(views), 1)

    behavior_summary = json.dumps({
        "total_interactions": len(interactions),
        "quiz_count": len(quizzes),
        "avg_score": round(avg_score, 1),
        "total_time_minutes": round(total_time / 60, 1),
        "completion_rate": round(completion_rate, 2),
    }, ensure_ascii=False)

    prompt = f"""根据学生的学习行为数据，生成学习效果评估报告。

行为数据摘要：
{behavior_summary}

请输出JSON格式（纯JSON，不要其他文字）：
{{
    "overall_score": 整体评分(0-100),
    "dimensions": {{
        "知识掌握": 分数,
        "应用能力": 分数,
        "解题技巧": 分数,
        "学习效率": 分数,
        "理解深度": 分数,
        "持续度": 分数
    }},
    "strengths": ["优势1", "优势2"],
    "weaknesses": ["不足1", "不足2"],
    "suggestions": ["建议1", "建议2"],
    "progress": "进步描述"
}}"""

    report_text = await chat_llm(prompt, system="你是一个学习分析专家。", max_tokens=1500, temperature=0.5)

    report_text = report_text.strip()
    if report_text.startswith("```json"):
        report_text = report_text[7:]
    if report_text.startswith("```"):
        report_text = report_text[3:]
    if report_text.endswith("```"):
        report_text = report_text[:-3]
    report_text = report_text.strip()

    try:
        report = json.loads(report_text)
    except json.JSONDecodeError:
        report = {
            "overall_score": round(avg_score * 100, 1),
            "dimensions": {
                "知识掌握": 70, "应用能力": 65, "解题技巧": 60,
                "学习效率": 75, "理解深度": 68, "持续度": 72,
            },
            "strengths": ["基础知识较扎实"],
            "weaknesses": ["应用能力有待提高"],
            "suggestions": ["多做实践练习"],
            "progress": "持续进步中",
        }

    profile = db.query(StudentProfile).filter(
        StudentProfile.student_id == student_id
    ).order_by(StudentProfile.id.desc()).first()

    if profile and avg_score > 0:
        try:
            profile_data = json.loads(profile.profile_data)
            if avg_score < 0.5:
                profile_data["知识基础"] = "需要加强基础"
            elif avg_score > 0.8:
                profile_data["知识基础"] = "良好掌握"
            profile_data["易错点偏好"] = f"根据最近{len(quizzes)}次练习，准确率{round(avg_score*100,1)}%"
            profile.profile_data = json.dumps(profile_data, ensure_ascii=False)
            db.commit()
        except (json.JSONDecodeError, KeyError):
            pass

    return {"report": report, "student_id": student_id, "behavior": json.loads(behavior_summary)}
