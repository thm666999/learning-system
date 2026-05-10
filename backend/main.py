import json
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base, SessionLocal
from models import Student, StudentProfile, Resource, LearningPath, Interaction
from config import CORS_ORIGINS
from routes.profile import router as profile_router
from routes.generate import router as generate_router
from routes.path import router as path_router
from routes.tutor import router as tutor_router
from routes.evaluate import router as evaluate_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    demo_student = db.query(Student).filter(Student.id == 1).first()
    if not demo_student:
        db.add(Student(id=1, name="演示学生"))
        db.commit()

        demo_profile = StudentProfile(
            student_id=1,
            profile_data=json.dumps({
                "知识基础": "初学者水平，对基础概念有初步了解",
                "认知风格": "视觉型学习，偏好图文结合的理解方式",
                "易错点偏好": "容易混淆相似概念，对细节考察容易出错",
                "学习节奏": "中等节奏，每周可投入6-8小时",
                "兴趣领域": "对实际应用案例感兴趣，偏好动手实践",
                "学习时段活跃度": "晚间活跃（19:00-22:00），周末全天",
            }, ensure_ascii=False),
        )
        db.add(demo_profile)

        demo_resources = [
            Resource(student_id=1, resource_type="document",
                     title="Python基础 课程讲解文档",
                     content=json.dumps({"type": "document",
                        "title": "Python基础 课程讲解文档",
                        "content": """# Python基础 课程讲解

## 1. Python简介
Python是一种高级、解释型、交互式的编程语言。

## 2. 基本语法
### 变量和数据类型
- int: 整数
- float: 浮点数
- str: 字符串
- list: 列表
- dict: 字典

### 控制流
```python
if condition:
    pass
elif condition:
    pass
else:
    pass
```

## 3. 函数
```python
def hello(name):
    return f"Hello, {name}!"
```"""}, ensure_ascii=False),
                     subject="Python基础"),
            Resource(student_id=1, resource_type="quiz",
                     title="Python基础 练习题",
                     content=json.dumps({"type": "quiz",
                        "title": "Python基础 练习题",
                        "content": [
                            {"type": "单选题", "question": "Python中正确的列表创建方式是？",
                             "options": ["A. list = ()", "B. list = []", "C. list = {}", "D. list = <>"],
                             "answer": "B", "difficulty": "简单", "analysis": "Python中使用[]创建列表"},
                        ]}, ensure_ascii=False),
                     subject="Python基础"),
            Resource(student_id=1, resource_type="mindmap",
                     title="Python基础 思维导图",
                     content=json.dumps({"type": "mindmap",
                        "title": "Python基础 思维导图",
                        "content": """# Python基础 思维导图
## 数据类型
- 数字
- 字符串
- 列表
- 字典
## 控制流
- if/else
- for循环
- while循环
## 函数
- 定义
- 参数传递
- 返回值"""}, ensure_ascii=False),
                     subject="Python基础"),
        ]
        for r in demo_resources:
            db.add(r)
        db.commit()
    db.close()
    yield


app = FastAPI(title="个性化学习资源生成系统", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile_router, prefix="/api", tags=["画像构建"])
app.include_router(generate_router, prefix="/api", tags=["资源生成"])
app.include_router(path_router, prefix="/api", tags=["学习路径"])
app.include_router(tutor_router, prefix="/api", tags=["智能辅导"])
app.include_router(evaluate_router, prefix="/api", tags=["学习评估"])


@app.get("/")
async def root():
    return {"message": "个性化学习资源生成与推送系统 API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
