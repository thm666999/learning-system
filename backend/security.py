import re
from config import SENSITIVE_WORDS, OPENAI_API_KEY
from llm import chat_llm


def check_sensitive(text: str) -> tuple[bool, str]:
    """Check if text contains sensitive content. Returns (is_safe, reason)."""
    text_lower = text.lower()
    for word in SENSITIVE_WORDS:
        if word.lower() in text_lower:
            return False, f"包含敏感词: {word}"
    return True, ""


async def fact_check(text: str, context: str = "") -> tuple[bool, str]:
    """Verify factual consistency of generated text."""
    if not OPENAI_API_KEY:
        return True, ""

    prompt = f"""你是一个事实核查员。请检查以下生成内容是否存在事实性错误、矛盾或幻觉。

生成内容：
{text}

相关上下文：
{context}

请分析：
1. 内容中是否有明显的事实错误？
2. 是否有前后矛盾？
3. 是否有看起来像幻觉的陈述？

请回复格式：
安全: 是/否
问题: (如果有问题，列出具体问题)
修正建议: (如果有问题，给出修正建议)"""

    try:
        result = await chat_llm(prompt, max_tokens=500)
        if "安全: 否" in result or "安全：否" in result:
            return False, result
        return True, result
    except Exception:
        return True, ""


def sanitize_text(text: str) -> str:
    """Remove or replace problematic content."""
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+])+', '[链接]', text)
    return text
