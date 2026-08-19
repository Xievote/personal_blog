"""
标签路由

学习要点：
- 按标签筛选文章
- 路由参数用 {} 捕获路径变量
"""
from math import ceil

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app import crud
from app.config import BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR
from app.database import get_db

router = APIRouter(prefix="/tag")

PER_PAGE = 10


@router.get("/{tag_name}", response_class=HTMLResponse)
def articles_by_tag(
    tag_name: str,
    request: Request,
    page: int = 1,
    db: Session = Depends(get_db),
):
    """按标签筛选文章"""
    if page < 1:
        page = 1

    skip = (page - 1) * PER_PAGE
    articles = crud.get_articles(db, skip=skip, limit=PER_PAGE, tag_name=tag_name)
    total = crud.get_article_count(db, tag_name=tag_name)
    total_pages = ceil(total / PER_PAGE) if total > 0 else 1

    tags = crud.get_tags(db)

    return request.app.state.templates.TemplateResponse(
        "tag.html",
        {
            "request": request,
            "title": f"标签: {tag_name}",
            "subtitle": BLOG_SUBTITLE,
            "author": BLOG_AUTHOR,
            "articles": articles,
            "tag_name": tag_name,
            "page": page,
            "total_pages": total_pages,
            "tags": tags,
            "active_nav": "tags",
        },
    )
