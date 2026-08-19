"""
CRUD 操作层

学习要点：
- CRUD = Create / Read / Update / Delete
- 所有数据库操作集中在这里，路由层只调用这些函数
- 分层让代码更清晰：路由 -> CRUD -> 数据库
"""
from typing import List, Optional

from sqlalchemy.orm import Session

from app import models


# ============ 文章 CRUD ============

def get_articles(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    tag_name: Optional[str] = None,
) -> List[models.Article]:
    """
    获取文章列表
    :param skip: 跳过多少条（分页用）
    :param limit: 取多少条
    :param tag_name: 按标签筛选（可选）
    """
    query = db.query(models.Article).filter(models.Article.is_published == True)

    if tag_name:
        query = query.filter(models.Article.tags.any(models.Tag.name == tag_name))

    # 按创建时间倒序排列（最新的在前）
    return query.order_by(models.Article.created_at.desc()).offset(skip).limit(limit).all()


def get_article_count(db: Session, tag_name: Optional[str] = None) -> int:
    """获取文章总数（分页用）"""
    query = db.query(models.Article).filter(models.Article.is_published == True)
    if tag_name:
        query = query.filter(models.Article.tags.any(models.Tag.name == tag_name))
    return query.count()


def get_article(db: Session, article_id: int) -> Optional[models.Article]:
    """获取单篇文章"""
    article = db.query(models.Article).filter(models.Article.id == article_id).first()
    return article


def get_article_by_title(db: Session, title: str) -> Optional[models.Article]:
    """按标题精确查找（用于 slug 路由）"""
    return db.query(models.Article).filter(models.Article.title == title).first()


def create_article(db: Session, title: str, content: str, summary: str = "",
                   cover_image: str = "", is_published: bool = True,
                   tags: Optional[List[str]] = None) -> models.Article:
    """创建文章"""
    tag_objects = _get_or_create_tags(db, tags or [])

    article = models.Article(
        title=title,
        summary=summary,
        content=content,
        cover_image=cover_image,
        is_published=is_published,
        tags=tag_objects,
    )
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def update_article(db: Session, article_id: int, **kwargs) -> Optional[models.Article]:
    """更新文章"""
    article = db.query(models.Article).filter(models.Article.id == article_id).first()
    if not article:
        return None

    tags = kwargs.pop("tags", None)
    for key, value in kwargs.items():
        if value is not None:
            setattr(article, key, value)

    if tags is not None:
        article.tags = _get_or_create_tags(db, tags)

    db.commit()
    db.refresh(article)
    return article


def delete_article(db: Session, article_id: int) -> bool:
    """删除文章"""
    article = db.query(models.Article).filter(models.Article.id == article_id).first()
    if not article:
        return False
    db.delete(article)
    db.commit()
    return True


def increment_views(db: Session, article_id: int):
    """增加浏览量"""
    article = db.query(models.Article).filter(models.Article.id == article_id).first()
    if article:
        article.views += 1
        db.commit()


# ============ 标签 CRUD ============

def get_tags(db: Session) -> List[models.Tag]:
    """获取所有标签"""
    return db.query(models.Tag).all()


def _get_or_create_tags(db: Session, tag_names: List[str]) -> List[models.Tag]:
    """根据标签名列表，获取或创建标签对象"""
    tags = []
    for name in tag_names:
        name = name.strip()
        if not name:
            continue
        tag = db.query(models.Tag).filter(models.Tag.name == name).first()
        if not tag:
            tag = models.Tag(name=name)
            db.add(tag)
            db.flush()  # 获取 id
        tags.append(tag)
    return tags
