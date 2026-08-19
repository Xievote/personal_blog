"""
FastAPI 应用入口

学习要点：
- FastAPI() 创建应用实例
- 中间件、路由、静态文件、模板引擎都在这里挂载
- startup 事件用于初始化数据库
"""
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR, TEMPLATES_DIR, STATIC_DIR
from app.database import Base, engine
from app.routers import articles, tags, pages

# ============================================================
# 创建 FastAPI 应用
# ============================================================
app = FastAPI(
    title=BLOG_TITLE,
    description="谢伏特的个人博客 - 基于 FastAPI 构建",
    version="1.0.0",
)

# ============================================================
# 挂载静态文件目录
# 访问 /static/xxx.css 会被映射到 static/css/xxx.css
# ============================================================
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# ============================================================
# 配置 Jinja2 模板引擎
# ============================================================
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
# 注册全局变量，所有模板可用
templates.env.globals["current_year"] = datetime.now().year
# 把模板引擎存到 app.state 上，路由里通过 request.app.state.templates 访问
app.state.templates = templates


# ============================================================
# 启动事件：自动创建数据库表
# ============================================================
@app.on_event("startup")
def startup():
    """应用启动时，自动创建所有数据库表（如果不存在的话）"""
    Base.metadata.create_all(bind=engine)


# ============================================================
# 注册路由
# ============================================================
app.include_router(articles.router)  # 首页、文章详情
app.include_router(tags.router)      # 标签筛选
app.include_router(pages.router)     # 关于页面等静态页


# ============================================================
# 404 处理
# ============================================================
@app.exception_handler(404)
async def not_found(request: Request, exc):
    return templates.TemplateResponse(
        "404.html",
        {"request": request, "title": "页面不存在"},
        status_code=404,
    )


# ============================================================
# 健康检查
# ============================================================
@app.get("/api/health")
def health_check():
    """API 健康检查端点"""
    return {"status": "ok", "message": f"{BLOG_TITLE} is running!"}


# ============================================================
# 把博客信息注入到所有模板的上下文
# ============================================================
@app.middleware("http")
async def add_blog_context(request: Request, call_next):
    """中间件：给每个请求注入博客基本信息"""
    response = await call_next(request)
    return response
