"""
FastAPI 应用入口

学习要点：
- FastAPI() 创建应用实例
- 中间件、路由、静态文件、模板引擎都在这里挂载
- startup 事件用于初始化数据库
"""
import os
import time
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import (
    BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR, TEMPLATES_DIR, STATIC_DIR,
    USE_POSTGRES, AUTO_CREATE_TABLES,
)
from app.seed import init_database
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
# CORS（可选）：如果静态页面单独托管在 CDN（与后端不同域），
# 在云托管控制台配置 CORS_ORIGINS=https://xxx.tcloudbaseapp.com,https://你的域名
# 不配置则允许所有来源（个人博客只读接口，风险可控）
# ============================================================
_cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins or ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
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
    """
    应用启动时初始化数据库：
    - PostgreSQL：建表 + 空库时自动导入示例数据；连接失败会重试（云托管 VPC / PG 刚启动时可能短暂不可达）
    - SQLite：只建表
    """
    if not AUTO_CREATE_TABLES:
        return

    max_attempts = 10 if USE_POSTGRES else 1
    for attempt in range(1, max_attempts + 1):
        try:
            init_database()
            return
        except Exception as exc:  # noqa: BLE001
            if attempt >= max_attempts:
                raise
            wait = min(2 * attempt, 10)
            print(f"[startup] 数据库初始化失败（第 {attempt} 次）：{exc}，{wait}s 后重试...")
            time.sleep(wait)


# ============================================================
# 注册路由
# ============================================================
app.include_router(articles.router)  # 首页、文章详情
app.include_router(tags.router)      # 标签筛选
app.include_router(pages.router)     # 关于页面等静态页


# 给后端路由加 /api 前缀别名：静态前端托管在 CDN 时，可通过 <后端域名>/api/... 访问
_api_routers = [articles.router, tags.router, pages.router]
for _r in _api_routers:
    app.include_router(_r, prefix="/api", include_in_schema=False)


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
    """API 健康检查端点（顺便探测数据库是否可用）"""
    from app.database import engine
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        return JSONResponse(
            status_code=503,
            content={"status": "error", "message": f"database unavailable: {exc}"},
        )
    return {"status": "ok", "db": "ok", "message": f"{BLOG_TITLE} is running!"}


@app.get("/health")
def health():
    """简版健康检查（Docker HEALTHCHECK 用）"""
    return {"status": "ok"}


# ============================================================
# 把博客信息注入到所有模板的上下文
# ============================================================
@app.middleware("http")
async def add_blog_context(request: Request, call_next):
    """中间件：给每个请求注入博客基本信息"""
    response = await call_next(request)
    return response
