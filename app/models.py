"""
数据库模型定义

学习要点：
- 每个类对应数据库中的一张表
- 类属性 = 表的列
- 关系（relationship）用于表达表与表之间的关联

本项目的表结构：
  articles（文章表）
    id, title, summary, content(markdown), tags, created_at, updated_at, is_published
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Table, ForeignKey, Identity
from sqlalchemy.orm import relationship

from app.database import Base

# 多对多关联表：文章 <-> 标签
article_tags = Table(
    "article_tags",
    Base.metadata,
    Column("article_id", Integer, ForeignKey("articles.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)


class Article(Base):
    """文章模型"""
    __tablename__ = "articles"

    id = Column(Integer, Identity(), primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="文章标题")
    summary = Column(String(500), default="", comment="文章摘要")
    content = Column(Text, nullable=False, comment="文章正文（Markdown 格式）")
    cover_image = Column(String(500), default="", comment="封面图 URL")
    is_published = Column(Boolean, default=True, comment="是否发布")
    views = Column(Integer, default=0, comment="浏览量")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 多对多关系：一篇文章可以有多个标签
    tags = relationship("Tag", secondary=article_tags, back_populates="articles")

    def __repr__(self):
        return f"<Article {self.id}: {self.title}>"


class Tag(Base):
    """标签模型"""
    __tablename__ = "tags"

    id = Column(Integer, Identity(), primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, comment="标签名称")

    # 多对多关系：一个标签可以关联多篇文章
    articles = relationship("Article", secondary=article_tags, back_populates="tags")

    def __repr__(self):
        return f"<Tag {self.id}: {self.name}>"
