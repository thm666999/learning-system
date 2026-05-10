import json
import asyncio
import traceback
from typing import Any
from llm import chat_llm, LLM_ENABLED
from security import check_sensitive, fact_check


class AgentResult:
    def __init__(self, agent_name: str, success: bool, data: Any, error: str = ""):
        self.agent_name = agent_name
        self.success = success
        self.data = data
        self.error = error


async def needs_analysis_agent(subject: str, profile: dict) -> AgentResult:
    """需求分析智能体：分析用户需求和知识点，生成学习需求报告"""
    try:
        profile_str = json.dumps(profile, ensure_ascii=False)
        prompt = f"""需求分析任务
知识点/课程主题：{subject}

学生画像：
{profile_str}

请分析：
1. 该知识点的核心学习目标
2. 目标学习者的知识起点
3. 推荐的资源类型组合
4. 预估学习时长
5. 重点和难点分析

请给出详细的需求分析报告。"""

        result = await chat_llm(prompt, system="你是一个专业的教育需求分析师。", max_tokens=1500)
        is_safe, reason = check_sensitive(result)
        if not is_safe:
            return AgentResult("需求分析智能体", False, {}, f"内容不合规: {reason}")

        if LLM_ENABLED:
            fc_ok, _ = await fact_check(result, f"Subject: {subject}")
            if not fc_ok:
                return AgentResult("需求分析智能体", False, {}, "事实核查未通过")

        return AgentResult("需求分析智能体", True, {"analysis": result, "subject": subject})
    except Exception as e:
        return AgentResult("需求分析智能体", False, {}, str(e))


async def document_agent(subject: str, analysis: str) -> AgentResult:
    """文档生成智能体：生成课程讲解文档和拓展阅读"""
    try:
        prompt = f"""根据以下需求分析，生成一份结构化的课程讲解文档（Markdown格式）：

知识点：{subject}
需求分析摘要：{analysis[:500]}

要求：
1. 包含：基本概念、核心原理、实践应用、总结
2. 使用Markdown格式，适当使用标题、列表、代码块
3. 内容深入浅出，适合自学
4. 包含至少3个实际应用示例"""

        doc = await chat_llm(prompt, system="你是专业的课程内容创作专家。", max_tokens=2500, temperature=0.7)
        is_safe, reason = check_sensitive(doc)
        if not is_safe:
            doc = f"# {subject} 课程讲解\n\n## 说明\n\n生成内容需要进行安全审核，请稍后再试。"

        if LLM_ENABLED:
            await fact_check(doc, f"Subject: {subject}")

        return AgentResult("文档生成智能体", True, {
            "type": "document",
            "title": f"{subject} 课程讲解文档",
            "content": doc,
        })
    except Exception as e:
        return AgentResult("文档生成智能体", False, {}, str(e))


async def reading_extension_agent(subject: str, analysis: str) -> AgentResult:
    """拓展阅读生成智能体"""
    try:
        prompt = f"""根据以下主题，生成拓展阅读材料（Markdown格式）：

主题：{subject}
需求分析：{analysis[:300]}

要求：
1. 推荐至少3个不同难度级别的阅读材料
2. 每个推荐包含：书名/文章名、难度级别、推荐理由
3. 包含实践项目建议
4. 包含在线资源推荐"""

        reading = await chat_llm(prompt, system="你是教育领域的阅读推荐专家。", max_tokens=2000)
        is_safe, _ = check_sensitive(reading)

        return AgentResult("拓展阅读智能体", True, {
            "type": "reading",
            "title": f"{subject} 拓展阅读",
            "content": reading if is_safe else "# 拓展阅读\n\n推荐内容正在准备中...",
        })
    except Exception as e:
        return AgentResult("拓展阅读智能体", False, {}, str(e))


async def quiz_agent(subject: str, analysis: str) -> AgentResult:
    """题库生成智能体：生成不同难度的练习题"""
    try:
        prompt = f"""根据以下知识点，生成一套练习题（纯JSON数组格式，不要其他文字）：

知识点：{subject}
需求分析：{analysis[:300]}

生成4道题，包含：
1. 2道单选题（1简单1中等）
2. 1道多选题（中等）
3. 1道填空题（困难）

每道题格式：
{{"type": "单选题", "question": "...", "options": ["A. ...", "B. ...", "C. ...", "D. ..."], "answer": "A", "difficulty": "简单/中等/困难", "analysis": "解析..."}}

只返回JSON数组，不要markdown代码块标记。"""

        result = await chat_llm(prompt, system="你是一个专业的试题出题专家。", max_tokens=2000, temperature=0.5)

        result = result.strip()
        if result.startswith("```json"):
            result = result[7:]
        if result.startswith("```"):
            result = result[3:]
        if result.endswith("```"):
            result = result[:-3]
        result = result.strip()

        try:
            questions = json.loads(result)
        except json.JSONDecodeError:
            questions = [
                {"type": "单选题", "question": f"关于{subject}，以下哪个描述是正确的？",
                 "options": ["A. 描述一", "B. 描述二", "C. 描述三", "D. 描述四"],
                 "answer": "A", "difficulty": "简单", "analysis": "这是基础概念的考查。"},
            ]

        is_safe, _ = check_sensitive(json.dumps(questions, ensure_ascii=False))
        if not is_safe:
            questions = [{"type": "单选题", "question": "题目生成中...", "options": ["A. 待定"], "answer": "A", "difficulty": "简单", "analysis": "待定"}]

        return AgentResult("题库生成智能体", True, {
            "type": "quiz",
            "title": f"{subject} 练习题",
            "content": questions,
        })
    except Exception as e:
        return AgentResult("题库生成智能体", False, {}, str(e))


async def mindmap_agent(subject: str, analysis: str) -> AgentResult:
    """思维导图生成智能体：输出可渲染的Markdown"""
    try:
        prompt = f"""根据以下知识点，生成一份思维导图（Markdown格式，用标题层级表示树形结构）：

知识点：{subject}
需求分析：{analysis[:300]}

要求：
1. 以 # 主题 为根节点
2. 使用 ## 表示一级分支
3. 使用 ### 表示二级分支
4. 使用 - 表示叶子节点
5. 结构完整，层次清晰
6. 包含：核心概念、原理、应用、常见问题、扩展阅读"""

        mindmap = await chat_llm(prompt, system="你是知识可视化专家，擅长将复杂知识整理为思维导图。", max_tokens=2000)
        is_safe, _ = check_sensitive(mindmap)

        return AgentResult("思维导图生成智能体", True, {
            "type": "mindmap",
            "title": f"{subject} 思维导图",
            "content": mindmap if is_safe else f"# {subject} 思维导图\n\n## 内容准备中",
        })
    except Exception as e:
        return AgentResult("思维导图生成智能体", False, {}, str(e))


async def multimodal_agent(subject: str, analysis: str) -> AgentResult:
    """多模态生成智能体：生成代码实操案例（含代码和说明）"""
    try:
        prompt = f"""根据以下知识点，生成一个实操代码案例（Markdown格式）：

知识点：{subject}
需求分析：{analysis[:300]}

要求：
1. 选择一个适合用代码演示的编程语言（Python优先）
2. 包含完整的可运行代码
3. 包含代码说明和使用方法
4. 包含预期输出结果
5. 代码要有实际教学意义"""

        code_demo = await chat_llm(prompt, system="你是编程教育专家，擅长设计教学代码示例。", max_tokens=2500)
        is_safe, _ = check_sensitive(code_demo)

        return AgentResult("多模态生成智能体", True, {
            "type": "multimodal",
            "title": f"{subject} 实操案例",
            "content": code_demo if is_safe else f"# {subject} 实操案例\n\n内容准备中...",
        })
    except Exception as e:
        return AgentResult("多模态生成智能体", False, {}, str(e))


async def generate_resources(subject: str, resource_types: list[str], profile: dict, task_id: str, task_store: dict):
    """Orchestrate all agents to generate resources."""
    analysis_result = await needs_analysis_agent(subject, profile)
    if not analysis_result.success:
        task_store[task_id] = {"status": "failed", "progress": 0, "resources": [], "error": analysis_result.error}
        return

    analysis = analysis_result.data.get("analysis", "")

    task_store[task_id] = {"status": "processing", "progress": 10, "resources": [], "analysis": analysis}
    await asyncio.sleep(0.5)

    agent_tasks = []
    agent_map = {
        "document": document_agent,
        "quiz": quiz_agent,
        "mindmap": mindmap_agent,
        "multimodal": multimodal_agent,
        "reading": reading_extension_agent,
    }

    for rtype in resource_types:
        if rtype in agent_map:
            agent_tasks.append(agent_map[rtype](subject, analysis))

    step = 80 // max(len(agent_tasks), 1)
    results = []

    for i, task in enumerate(agent_tasks):
        result = await task
        results.append(result)
        task_store[task_id]["progress"] = 10 + (i + 1) * step
        task_store[task_id]["resources"] = [
            r.data for r in results if r.success and r.data
        ]

    task_store[task_id]["progress"] = 100
    task_store[task_id]["status"] = "completed"
    task_store[task_id]["resources"] = [
        r.data for r in results if r.success and r.data
    ]
