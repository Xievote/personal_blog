"""
文章路由

学习要点：
- APIRouter 用于将路由分组，方便管理
- HTMLResponse 返回渲染好的 HTML 页面
- 依赖注入 get_db 自动管理数据库连接
"""
from math import ceil

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app import crud
from app.config import BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR
from app.database import get_db
from app.markdown_utils import render_markdown

router = APIRouter()

# 每页显示的文章数
PER_PAGE = 10


@router.get("/", response_class=HTMLResponse)
def article_list(request: Request, page: int = 1, db: Session = Depends(get_db)):
    """首页 - 文章列表"""
    if page < 1:
        page = 1

    skip = (page - 1) * PER_PAGE
    articles = crud.get_articles(db, skip=skip, limit=PER_PAGE)
    total = crud.get_article_count(db)
    total_pages = ceil(total / PER_PAGE) if total > 0 else 1

    # 获取所有标签（侧边栏用）
    tags = crud.get_tags(db)

    return request.app.state.templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": BLOG_TITLE,
            "subtitle": BLOG_SUBTITLE,
            "author": BLOG_AUTHOR,
            "articles": articles,
            "page": page,
            "total_pages": total_pages,
            "tags": tags,
            "active_nav": "home",
        },
    )


@router.get("/article/{article_id}", response_class=HTMLResponse)
def article_detail(article_id: int, request: Request, db: Session = Depends(get_db)):
    """文章详情页"""
    article = crud.get_article(db, article_id)
    if not article or not article.is_published:
        return request.app.state.templates.TemplateResponse(
            "404.html", {"request": request, "title": "文章不存在"}, status_code=404
        )

    # 增加浏览量
    crud.increment_views(db, article_id)

    # 重新获取（浏览量更新后的数据）
    article = crud.get_article(db, article_id)

    # 将 Markdown 渲染为 HTML
    content_html = render_markdown(article.content)

    tags = crud.get_tags(db)

    return request.app.state.templates.TemplateResponse(
        "article_detail.html",
        {
            "request": request,
            "title": article.title,
            "subtitle": BLOG_SUBTITLE,
            "author": BLOG_AUTHOR,
            "article": article,
            "content_html": content_html,
            "tags": tags,
            "active_nav": "",
        },
    )
