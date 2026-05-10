import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")

DATABASE_URL = "sqlite:///./learning.db"
CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

SENSITIVE_WORDS = [
    "暴力", "色情", "赌博", "毒品", "枪支", "恐怖", "反动", "邪教",
    "自杀", "伤害他人", "违法", "仇恨", "歧视", "血腥",
]

PROFILE_DIMENSIONS = [
    "知识基础",
    "认知风格",
    "易错点偏好",
    "学习节奏",
    "兴趣领域",
    "学习时段活跃度",
]
