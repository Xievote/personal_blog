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
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import (
    BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR, TEMPLATES_DIR, STATIC_DIR,
    AUTO_CREATE_TABLES, USE_POSTGRES,
)
from app import database as db_mod
from app.seed import init_database, health_check_db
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
    应用启动时初始化数据库。

    关键：容器必须尽快开始监听端口，云托管才能在健康检查时间内判定部署成功。
    所以这里遇到 PostgreSQL 连不上时不会无限阻塞：
    - 最多等待 DB_INIT_WAIT 秒（默认 20s）
    - 仍连不上且 DB_FALLBACK=auto（默认）→ 降级到 SQLite，先让服务跑起来
    - 想强制只用 PostgreSQL 时设置 DB_FALLBACK=off，此时连不上会继续重试（部署会失败，日志可见）
    """
    if not AUTO_CREATE_TABLES:
        return

    ok = init_database()
    if ok:
        return

    # 严格模式（DB_FALLBACK=off）：数据库连不上就继续重试；
    # 重试耗尽后退出进程，让平台重新拉起实例（避免"带病"运行）
    for attempt in range(1, 61):
        time.sleep(5)
        print(f"[startup] 严格模式（DB_FALLBACK=off），第 {attempt} 次重试数据库初始化...")
        # 严格模式：不降级，每次只尝试一次连接，然后等待
        if _try_init_strict():
            return
    print("[startup] 数据库始终不可用，进程退出（请检查 DATABASE_URL）")
    os._exit(1)


def _try_init_strict() -> bool:
    """严格模式：只在 PostgreSQL 上尝试一次初始化，失败返回 False（用于循环重试）"""
    from app import seed as seed_mod
    try:
        seed_mod._init_postgres()
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"[startup] PostgreSQL 初始化失败：{exc}")
        return False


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
    db_ok, backend = health_check_db()
    if not db_ok:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "message": f"database unavailable: {backend}"},
        )
    degraded = db_mod.ACTIVE_BACKEND == "sqlite" and USE_POSTGRES
    return {
        "status": "ok",
        "db": "ok",
        "backend": backend,
        "degraded": degraded,
        "message": f"{BLOG_TITLE} is running!",
    }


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
