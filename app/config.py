"""
应用配置模块

学习要点：
- 集中管理所有配置项，方便维护
- 通过环境变量区分「本地开发」与「云托管部署」
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent


def _normalize_database_url(url: str) -> str:
    """
    规范化数据库连接串，让它能直接被 SQLAlchemy 2.x 使用：
    - postgres://  / postgresql://      -> postgresql+psycopg://   （云托管/云开发注入的格式）
    - postgresql+psycopg2://            -> postgresql+psycopg://
    """
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    if url.startswith("postgresql+psycopg2://"):
        return "postgresql+psycopg://" + url[len("postgresql+psycopg2://"):]
    return url


# ============================================================
# 数据库配置
# - 云端/生产：优先读取环境变量 DATABASE_URL（PostgreSQL，云托管控制台配置）
# - 本地开发：没有 DATABASE_URL 时回退到 SQLite（data/blog.db）
# ============================================================
_ENV_DATABASE_URL = (os.getenv("DATABASE_URL") or "").strip()
_PG_PASSWORD = os.getenv("PGPASSWORD") or ""


def _build_from_pg_vars() -> str:
    """
    兜底：没有 DATABASE_URL 时，用 PG* 分项环境变量拼连接串
    支持 CloudBase 云托管自动注入的变量（PGHOST/PGPORT/PGDATABASE/PGUSER/PGPASSWORD），
    以及直连/连接池专用变量（PG_DIRECT_HOST/PG_POOL_HOST 等）
    """
    host = os.getenv("PG_DIRECT_HOST") or os.getenv("PGHOST") or ""
    if not host:
        return ""
    port = os.getenv("PG_DIRECT_PORT") or os.getenv("PGPORT") or "5432"
    db = os.getenv("PGDATABASE") or "postgres"
    user = os.getenv("PGUSER") or "postgres"
    from urllib.parse import quote_plus

    return f"postgresql+psycopg://{quote_plus(user)}:{quote_plus(_PG_PASSWORD)}@{host}:{port}/{db}"


if _ENV_DATABASE_URL:
    USE_POSTGRES = True
    DATABASE_URL = _normalize_database_url(_ENV_DATABASE_URL)
elif _build_from_pg_vars():
    USE_POSTGRES = True
    DATABASE_URL = _build_from_pg_vars()
else:
    USE_POSTGRES = False
    DATABASE_URL = f"sqlite:///{BASE_DIR / 'data' / 'blog.db'}"

# PostgreSQL 是否需要 SSL（云托管/云开发部分实例强制 SSL）：
# - "require"：加密但不校验证书（最省事，适合内网/自签发证书）
# - "prefer" ：先尝试 SSL，服务端不支持则明文
# - 留空：根据连接串里的 sslmode 决定
PG_SSLMODE = (os.getenv("PG_SSLMODE") or "").strip()

# 示例数据目录（Docker 镜像内预置的 SQLite 种子库，用于首次启动时导入到 PostgreSQL）
DATA_DIR = BASE_DIR / "data"
SEED_DB_PATH = DATA_DIR / "blog.db"
SEED_MARKER = DATA_DIR / ".seeded"  # 旧方案用的标记文件，保留兼容

# 是否在启动时自动建表
AUTO_CREATE_TABLES = (os.getenv("AUTO_CREATE_TABLES", "true").strip().lower()
                      not in ("0", "false", "no", "off"))

# 是否在 PostgreSQL 首次启动（空库）时自动导入示例文章
AUTO_SEED = (os.getenv("AUTO_SEED", "true").strip().lower()
             not in ("0", "false", "no", "off"))

# 数据库连接超时（秒）：连不上时尽快失败，避免请求长时间挂起
DB_CONNECT_TIMEOUT = int(os.getenv("DB_CONNECT_TIMEOUT", "5"))

# ============================================================
# 无 DATABASE_URL / 不可达时的降级策略（云托管首次部署时很有用）
# - "auto"： PostgreSQL 配置了但连不上时，等待 DB_INIT_WAIT 秒；
#           若仍连不上，回退到 SQLite（data/blog.db），保证服务能启动并通过健康检查
# - "off" ： 严格模式，连不上直接报错（本地开发 / 生产稳定后可用）
# ============================================================
DB_FALLBACK = (os.getenv("DB_FALLBACK", "auto").strip().lower() not in ("0", "false", "no", "off"))
DB_INIT_WAIT = int(os.getenv("DB_INIT_WAIT", "20"))   # 启动时等待 DB 就绪的最长秒数

# 模板和静态文件目录
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# 博客基本信息
BLOG_TITLE = "谢伏特的个人网站"
BLOG_SUBTITLE = "记录学习与思考的个人空间"
BLOG_AUTHOR = "谢伏特"
BLOG_DESCRIPTION = "一个关于编程、技术与生活的个人博客。"
