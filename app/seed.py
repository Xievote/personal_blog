"""
数据库初始化（云托管 / 本地通用）

容器是无状态的，SQLite 不能上线，因此生产环境使用 PostgreSQL：
- 启动时自动建表（create_all 幂等）
- PostgreSQL 且是空库时，自动导入示例数据（优先迁移本地 data/blog.db，否则写入内置示例文章）
"""
import sqlite3
from datetime import datetime

from sqlalchemy import inspect

from app import models
from app.config import SEED_DB_PATH, USE_POSTGRES
from app.database import Base, SessionLocal, engine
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


def init_database() -> None:
    """应用启动时调用：建表 + PostgreSQL 空库时自动导入示例数据"""
    Base.metadata.create_all(bind=engine)

    if not USE_POSTGRES:
        return

    db = SessionLocal()
    try:
        existing = db.query(models.Article).count()
        if existing > 0:
            return
        if _local_seed_db_has_data():
            _migrate_from_local_sqlite(db)
            print(f"[seed] 已从 data/blog.db 迁移 {db.query(models.Article).count()} 篇文章到 PostgreSQL")
        else:
            count = seed_articles(db)
            print(f"[seed] PostgreSQL 空库，已导入 {count} 篇示例文章")
    finally:
        db.close()


def list_tables():
    """排障用：列出当前数据库的所有表"""
    return inspect(engine).get_table_names()
