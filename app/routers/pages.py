"""
静态页面路由（关于页面等）

学习要点：
- 不涉及数据库操作，直接渲染模板
- 用于展示固定内容页面
"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app import crud
from app.config import BLOG_TITLE, BLOG_SUBTITLE, BLOG_AUTHOR, BLOG_DESCRIPTION
from app.database import get_db

router = APIRouter()


@router.get("/about", response_class=HTMLResponse)
def about_page(request: Request, db: Session = Depends(get_db)):
    """关于页面"""
    tags = crud.get_tags(db)
    # 获取文章总数
    article_count = crud.get_article_count(db)

    return request.app.state.templates.TemplateResponse(
        "about.html",
        {
            "request": request,
            "title": "关于我",
            "subtitle": BLOG_SUBTITLE,
            "author": BLOG_AUTHOR,
            "blog_description": BLOG_DESCRIPTION,
            "article_count": article_count,
            "tags": tags,
            "active_nav": "about",
        },
    )
