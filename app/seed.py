"""
数据库初始化（云托管 / 本地通用）

容器是无状态的，SQLite 不能作为线上主库，因此生产环境使用 PostgreSQL：
- 启动时自动建表（create_all 幂等）
- PostgreSQL 且是空库时，自动导入示例数据（优先迁移本地 data/blog.db，否则写入内置示例文章）
- 如果 PostgreSQL 不可达（环境变量没配 / 网络不通 / 密码错），
  可按 DB_FALLBACK 降级到 SQLite，先让容器跑起来（此时首页可访问，/api/health 会报告数据库异常，便于排查）
"""
import sqlite3
import time
from datetime import datetime

from sqlalchemy import inspect, text

from app import database as db_mod
from app import models
from app.config import (
    AUTO_CREATE_TABLES, AUTO_SEED, DB_FALLBACK, DB_INIT_WAIT,
    SEED_DB_PATH, USE_POSTGRES,
)
from app.seed_data import seed_articles


def _local_seed_db_has_data() -> bool:
    """本地 data/blog.db 是否存在且有文章（用于把本地数据迁移到 PostgreSQL）"""
    if not SEED_DB_PATH.exists():
        return False
    try:
        conn = sqlite3.connect(str(SEED_DB_PATH))
        try:
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='articles'"
            ).fetchone()
            if row:
                return conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0] > 0
        finally:
            conn.close()
    except sqlite3.Error:
        return False
    return False


def _parse_dt(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _migrate_from_local_sqlite(db) -> None:
    """把本地 SQLite（data/blog.db）中的文章/标签迁移到当前数据库"""
    conn = sqlite3.connect(str(SEED_DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        tag_map = {}
        for tag in conn.execute("SELECT id, name FROM tags ORDER BY id").fetchall():
            existing = db.query(models.Tag).filter(models.Tag.name == tag["name"]).first()
            if not existing:
                existing = models.Tag(name=tag["name"])
                db.add(existing)
                db.flush()
            tag_map[tag["id"]] = existing

        article_tags = {}
        for link in conn.execute("SELECT article_id, tag_id FROM article_tags").fetchall():
            tag = tag_map.get(link["tag_id"])
            if tag is not None:
                article_tags.setdefault(link["article_id"], []).append(tag)

        for row in conn.execute(
            "SELECT id, title, summary, content, cover_image, is_published, views,"
            " created_at, updated_at FROM articles ORDER BY id"
        ).fetchall():
            db.add(models.Article(
                title=row["title"],
                summary=row["summary"] or "",
                content=row["content"],
                cover_image=row["cover_image"] or "",
                is_published=bool(row["is_published"]),
                views=row["views"] or 0,
                created_at=_parse_dt(row["created_at"]) or datetime.utcnow(),
                updated_at=_parse_dt(row["updated_at"]) or datetime.utcnow(),
                tags=article_tags.get(row["id"], []),
            ))
        db.commit()
    finally:
        conn.close()


def _init_sqlite() -> None:
    """在 SQLite 上建表（降级 / 本地开发）"""
    db_mod.Base.metadata.create_all(bind=db_mod.engine)


def _init_postgres() -> None:
    """在 PostgreSQL 上建表 + 空库时导入示例数据"""
    db_mod.Base.metadata.create_all(bind=db_mod.engine)

    db = db_mod.SessionLocal()
    try:
        existing = db.query(models.Article).count()
        if existing > 0 or not AUTO_SEED:
            return
        if _local_seed_db_has_data():
            _migrate_from_local_sqlite(db)
            print(f"[seed] 已从 data/blog.db 迁移 {db.query(models.Article).count()} 篇文章到 PostgreSQL")
        else:
            count = seed_articles(db)
            print(f"[seed] PostgreSQL 空库，已导入 {count} 篇示例文章")
    finally:
        db.close()


def init_database(*, allow_wait: bool = True) -> bool:
    """
    应用启动时调用。返回 True 表示初始化完成（或已降级）；False 表示严格模式下数据库仍不可用。

    流程（单次连接本身受 connect_timeout 限制，最坏耗时为 DB_CONNECT_TIMEOUT 秒）：
    1. 没配 PostgreSQL → 直接用 SQLite（本地开发 / 云端完全没配数据库时）
    2. 配了 PostgreSQL → 重试直到 DB_INIT_WAIT 秒上限
       - 其中任意一次成功：建表 + 空库自动导入
       - 超时仍失败：DB_FALLBACK 开启 → 降级到 SQLite（容器照常启动）；否则返回 False
    """
    if not AUTO_CREATE_TABLES:
        return True

    if not USE_POSTGRES:
        _init_sqlite()
        return True

    deadline = time.monotonic() + max(0, DB_INIT_WAIT)
    attempt = 0
    last_error = None
    while True:
        attempt += 1
        try:
            _init_postgres()
            print(f"[startup] PostgreSQL 已连接，数据库初始化完成（第 {attempt} 次尝试）")
            return True
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            print(f"[startup] PostgreSQL 暂不可用（第 {attempt} 次尝试）：{exc}")

        if not allow_wait or time.monotonic() >= deadline:
            break
        time.sleep(min(1.0, max(0.0, deadline - time.monotonic())))

    if DB_FALLBACK:
        db_mod.switch_to_sqlite()
        _init_sqlite()
        print(
            "[startup] PostgreSQL 仍不可用，已降级到本地 SQLite，服务继续启动。"
            f"原因：{last_error}"
            " 请检查云托管环境变量 DATABASE_URL / PG* 是否正确、数据库是否可达；"
            "修复后重启实例会自动切回 PostgreSQL。"
        )
        return True

    print(f"[startup] PostgreSQL 不可用，严格模式（DB_FALLBACK=false）：{last_error}")
    return False


def health_check_db() -> tuple:
    """返回 (是否可用, 当前后端或错误信息)"""
    try:
        with db_mod.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, db_mod.ACTIVE_BACKEND
    except Exception as exc:  # noqa: BLE001
        return False, f"{db_mod.ACTIVE_BACKEND}: {exc}"


def list_tables():
    """排障用：列出当前数据库的所有表"""
    return inspect(db_mod.engine).get_table_names()
