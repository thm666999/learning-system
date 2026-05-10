import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Resource, Interaction
from schemas import TutorRequest, TutorResponse
from llm import chat_llm

router = APIRouter()


@router.post("/tutor/ask", response_model=TutorResponse)
async def tutor_ask(req: TutorRequest, db: Session = Depends(get_db)):
    context_parts = []

    if req.context:
        resources = db.query(Resource).filter(
            Resource.title.contains(req.context[:50])
        ).limit(3).all()
        for r in resources:
            try:
                content = json.loads(r.content) if isinstance(r.content, str) else r.content
                if isinstance(content, dict) and "content" in content:
                    context_parts.append(content["content"][:500])
                elif isinstance(content, str):
                    context_parts.append(content[:500])
            except (json.JSONDecodeError, TypeError):
                pass

    context_str = "\n\n".join(context_parts[:3]) if context_parts else req.context or ""

    prompt = f"""请回答学生的学习问题。如果提供了相关上下文，请基于上下文回答。

学生问题：{req.question}

参考上下文：
{context_str[:1000]}

请给出详细解答，包含：
1. 问题分析
2. 知识点讲解
3. 具体示例（如有代码需求，用代码块展示）
4. 常见误区提示"""

    answer = await chat_llm(prompt, system="你是一个耐心细致的AI学习辅导老师。", max_tokens=2000, temperature=0.7)

    image_url = ""

    if len(answer) > 100:
        image_prompt = f"为以下教学内容生成一张配套插图：{req.question[:100]}"
        image_result = await _generate_image(image_prompt)
        if image_result:
            image_url = image_result

    return TutorResponse(answer=answer, image_url=image_url)


async def _generate_image(prompt: str) -> str:
    """Generate an image using a simple SVG placeholder."""
    import hashlib
    color = "#" + hashlib.md5(prompt.encode()).hexdigest()[:6]
    text = prompt[:30]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="400">
  <rect width="800" height="400" fill="{color}22"/>
  <rect x="50" y="50" width="700" height="300" rx="10" fill="white" opacity="0.9"/>
  <text x="400" y="180" text-anchor="middle" font-size="24" fill="#333" font-family="sans-serif">{text}</text>
  <text x="400" y="230" text-anchor="middle" font-size="16" fill="#666" font-family="sans-serif">AI 生成教学插图</text>
  <text x="400" y="260" text-anchor="middle" font-size="14" fill="#999" font-family="sans-serif">点击查看大图</text>
</svg>'''
    return f"data:image/svg+xml;base64,{__import__('base64').b64encode(svg.encode()).decode()}"


@router.post("/interaction")
async def record_interaction(student_id: int, resource_id: int = 0, action_type: str = "view",
                              score: float = 0.0, time_spent: int = 0, db: Session = Depends(get_db)):
    interaction = Interaction(
        student_id=student_id,
        resource_id=resource_id if resource_id else None,
        action_type=action_type,
        score=score if score else None,
        time_spent=time_spent if time_spent else None,
    )
    db.add(interaction)
    db.commit()
    return {"status": "ok"}
