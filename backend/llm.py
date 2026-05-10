import json
from typing import AsyncGenerator
from config import OPENAI_API_KEY, OPENAI_API_BASE, LLM_PROVIDER, ZHIPU_API_KEY, MODEL_NAME

LLM_ENABLED = (bool(OPENAI_API_KEY) and OPENAI_API_KEY != "sk-your-key-here") or bool(ZHIPU_API_KEY)


async def chat_llm(prompt: str, system: str = "", max_tokens: int = 2048, temperature: float = 0.7) -> str:
    """Call LLM and return full response text."""
    if not LLM_ENABLED:
        return mock_llm_response(prompt, system)

    if LLM_PROVIDER == "zhipu" and ZHIPU_API_KEY:
        return await _call_zhipu(prompt, system, max_tokens, temperature)
    else:
        return await _call_openai(prompt, system, max_tokens, temperature)


async def stream_llm(prompt: str, system: str = "", max_tokens: int = 2048, temperature: float = 0.7) -> AsyncGenerator[str, None]:
    """Stream LLM response token by token."""
    if not LLM_ENABLED:
        text = mock_llm_response(prompt, system)
        words = text.split(" ")
        for i, word in enumerate(words):
            yield word + (" " if i < len(words) - 1 else "")
            import asyncio
            await asyncio.sleep(0.03)
        return

    if LLM_PROVIDER == "zhipu" and ZHIPU_API_KEY:
        text = await _call_zhipu(prompt, system, max_tokens, temperature)
        words = text.split(" ")
        for i, word in enumerate(words):
            yield word + (" " if i < len(words) - 1 else "")
            import asyncio
            await asyncio.sleep(0.03)
    else:
        async for chunk in _stream_openai(prompt, system, max_tokens, temperature):
            yield chunk


async def _call_openai(prompt: str, system: str, max_tokens: int, temperature: float) -> str:
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_API_BASE)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return response.choices[0].message.content or ""


async def _stream_openai(prompt: str, system: str, max_tokens: int, temperature: float) -> AsyncGenerator[str, None]:
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_API_BASE)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
        stream=True,
    )
    async for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


async def _call_zhipu(prompt: str, system: str, max_tokens: int, temperature: float) -> str:
    import httpx
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {"Authorization": f"Bearer {ZHIPU_API_KEY}", "Content-Type": "application/json"}
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(url, json={
            "model": "glm-4",
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        })
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def mock_llm_response(prompt: str, system: str = "") -> str:
    """Generate mock LLM responses for demo when no API key is available."""
    prompt_lower = prompt.lower()

    if "抽取用户画像" in prompt or "profile" in prompt_lower:
        return json.dumps({
            "知识基础": "初学者水平，对基础概念有初步了解",
            "认知风格": "视觉型学习，偏好图文结合的理解方式",
            "易错点偏好": "容易混淆相似概念，对细节考察容易出错",
            "学习节奏": "中等节奏，每周可投入6-8小时",
            "兴趣领域": "对实际应用案例感兴趣，偏好动手实践",
            "学习时段活跃度": "晚间活跃（19:00-22:00），周末全天",
        }, ensure_ascii=False)

    if "需求分析" in prompt or "analyze" in prompt_lower:
        return f"""需求分析报告：
- 知识点：{prompt[:50]}
- 目标受众：中等基础学习者
- 学习目标：掌握核心概念并能实际应用
- 推荐资源类型：文档讲解 + 练习题 + 思维导图
- 预估学习时长：3-4小时"""

    if "课程讲解" in prompt or "document" in prompt_lower or "文档" in prompt:
        return f"""# {prompt[:30]} 课程讲解

## 1. 基本概念

{prompt[:30]}是计算机科学中的重要概念，理解它对于深入学习相关领域至关重要。

## 2. 核心原理

### 2.1 定义与概述
{prompt[:30]}涉及多个方面的知识，下面我们将从基础开始逐步深入。

### 2.2 关键要点
1. **要点一**：理解基本定义和适用范围
2. **要点二**：掌握核心操作和实现方法
3. **要点三**：了解常见应用场景

## 3. 实践应用

在实际开发中，{prompt[:30]}有以下常见应用场景：
- 场景一：基础数据处理
- 场景二：算法优化
- 场景三：系统架构设计

## 4. 总结

通过本课程的学习，你应该对{prompt[:30]}有了全面的认识。建议通过练习题巩固所学知识。"""

    if "练习题" in prompt or "quiz" in prompt_lower or "题目" in prompt:
        return json.dumps([
            {
                "type": "单选题",
                "question": f"关于{prompt[:20]}，以下哪个描述是正确的？",
                "options": ["A. 描述一", "B. 描述二", "C. 描述三", "D. 描述四"],
                "answer": "B",
                "difficulty": "简单",
                "analysis": "本题考查基本概念。根据定义，描述二是正确的。"
            },
            {
                "type": "单选题",
                "question": f"在{prompt[:20]}的应用中，哪一项是最佳实践？",
                "options": ["A. 方案甲", "B. 方案乙", "C. 方案丙", "D. 方案丁"],
                "answer": "C",
                "difficulty": "中等",
                "analysis": "方案丙是最佳实践，因为它兼顾了效率和可维护性。"
            },
            {
                "type": "多选题",
                "question": f"以下哪些选项属于{prompt[:20]}的特性？（多选）",
                "options": ["A. 特性一", "B. 特性二", "C. 特性三", "D. 特性四"],
                "answer": ["A", "C", "D"],
                "difficulty": "中等",
                "analysis": "特性一、三、四都是{prompt[:20]}的核心特性，特性二属于其他范畴。"
            },
            {
                "type": "填空题",
                "question": f"{prompt[:20]}的核心思想是____，它通过____来实现。",
                "answer": "抽象与封装, 接口隔离",
                "difficulty": "困难",
                "analysis": "抽象与封装是核心思想，接口隔离是其主要实现方式。"
            }
        ], ensure_ascii=False)

    if "思维导图" in prompt or "mindmap" in prompt_lower:
        return f"""# {prompt[:30]} 思维导图

## 核心概念
### 定义
- 基本定义
- 适用范围
- 重要性

### 分类
- 类型一
  - 子类型A
  - 子类型B
- 类型二
  - 子类型C
  - 子类型D

## 核心原理
### 基础理论
- 理论基础一
- 理论基础二

### 工作机制
- 步骤1: 输入处理
- 步骤2: 核心运算
- 步骤3: 输出结果

## 实践应用
### 应用场景
- 场景一: 数据处理
- 场景二: 系统优化
- 场景三: 算法实现

### 最佳实践
- 规范一
- 规范二
- 规范三

## 常见问题
### 易错点
- 易错点一
- 易错点二

### 解决方案
- 方案一
- 方案二

## 扩展阅读
- 进阶主题一
- 进阶主题二"""

    if "拓展阅读" in prompt or "reading" in prompt_lower:
        return f"""# 拓展阅读：{prompt[:30]}

## 推荐阅读材料

### 入门级
1. **《{prompt[:20]}入门》** - 适合初学者，从零开始系统学习
2. **《{prompt[:20]}实战指南》** - 通过实际案例快速上手

### 进阶级
3. **《高性能{prompt[:20]}》** - 深入探讨性能优化技巧
4. **《{prompt[:20]}设计模式》** - 学习最佳实践和设计思路

### 专家级
5. **《{prompt[:20]}原理剖析》** - 深入底层原理
6. **《分布式{prompt[:20]}系统》** - 大规模系统设计

## 实践项目推荐
1. **项目一**：构建一个基础的{prompt[:20]}应用
2. **项目二**：优化现有系统的性能和可扩展性

## 在线资源
- 官方文档和教程
- 开源项目源码阅读
- 技术社区讨论"""

    if "学习路径" in prompt or "path" in prompt_lower or "规划" in prompt:
        return json.dumps([
            {"step": 1, "title": "基础概念学习", "type": "document", "duration_min": 45, "description": "掌握核心基础概念"},
            {"step": 2, "title": "基础练习", "type": "quiz", "duration_min": 30, "description": "通过练习巩固基础"},
            {"step": 3, "title": "知识梳理", "type": "mindmap", "duration_min": 20, "description": "构建知识框架"},
            {"step": 4, "title": "拓展阅读", "type": "reading", "duration_min": 40, "description": "深入理解相关知识"},
            {"step": 5, "title": "进阶练习", "type": "quiz", "duration_min": 35, "description": "挑战更高难度题目"},
            {"step": 6, "title": "实践项目", "type": "multimodal", "duration_min": 60, "description": "动手实践巩固所学"},
        ], ensure_ascii=False)

    if "辅导" in prompt or "tutor" in prompt_lower or "问答" in prompt:
        return f"""## 问题分析

您提出的问题涉及{prompt[:30]}的核心内容。

## 详细解答

### 基础知识回顾
首先，我们需要理解相关的基础概念。{prompt[:30]}是指...

### 逐步解析
1. **第一步**：明确问题范围
2. **第二步**：分析关键点
3. **第三步**：给出解决方案

### 具体示例
下面通过一个具体示例来说明：

```python
# 示例代码
def example():
    # 这里是一个相关示例
    result = "具体实现"
    return result
```

### 常见误区
- ❌ 错误理解：...
- ✅ 正确理解：...

## 总结
记住核心要点：实践是掌握知识的最好方式。"""

    if "评估报告" in prompt or "evaluate" in prompt_lower or "评估" in prompt:
        return json.dumps({
            "overall_score": 78.5,
            "dimensions": {
                "知识掌握": 82,
                "应用能力": 75,
                "解题技巧": 70,
                "学习效率": 85,
                "理解深度": 78,
                "持续度": 80
            },
            "strengths": ["基础知识扎实", "学习效率高"],
            "weaknesses": ["解题技巧有待提高", "应用能力需加强"],
            "suggestions": ["多做应用题练习", "尝试项目实践"],
            "progress": "+5% compared to last week"
        }, ensure_ascii=False)

    if "事实核查" in prompt:
        return "安全: 是\n问题: 无\n修正建议: 内容准确，无需修改。"

    return f"""关于"{prompt[:50]}"的解答：

这是一个很值得探讨的话题。从基础层面来看，我们需要先理解核心概念，然后逐步深入。

## 关键要点
1. 理论基础：理解基本定义和原理
2. 实践方法：通过练习巩固
3. 进阶方向：深入研究更复杂的应用

建议先从基础概念入手，逐步建立起完整的知识体系。"""
