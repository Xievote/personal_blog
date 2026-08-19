"""
Pydantic 数据模型（Schema）

学习要点：
- models.py 中的 SQLAlchemy 模型 = 数据库结构
- schemas.py 中的 Pydantic 模型 = API 数据格式（请求/响应）
- 两套模型分离，可以灵活控制哪些字段暴露给 API
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class TagBase(BaseModel):
    name: str = Field(..., max_length=50, description="标签名称")


class TagResponse(TagBase):
    id: int
    article_count: int = 0

    class Config:
        from_attributes = True  # 允许从 ORM 对象自动转换


class ArticleBase(BaseModel):
    title: str = Field(..., max_length=200, description="文章标题")
    summary: str = Field(default="", max_length=500, description="文章摘要")
    content: str = Field(..., description="文章正文（Markdown）")
    cover_image: str = Field(default="", description="封面图 URL")
    is_published: bool = Field(default=True, description="是否发布")


class ArticleCreate(ArticleBase):
    """创建文章时的请求体"""
    tags: List[str] = Field(default_factory=list, description="标签名称列表")


class ArticleUpdate(BaseModel):
    """更新文章时的请求体（所有字段可选）"""
    title: Optional[str] = Field(None, max_length=200)
    summary: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None
    is_published: Optional[bool] = None
    tags: Optional[List[str]] = None


class ArticleResponse(ArticleBase):
    """文章列表/详情响应"""
    id: int
    views: int
    created_at: datetime
    updated_at: datetime
    tags: List[TagResponse] = []

    class Config:
        from_attributes = True
