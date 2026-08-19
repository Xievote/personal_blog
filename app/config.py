"""
应用配置模块

学习要点：
- 使用 pydantic-settings 或简单类来管理配置
- 集中管理所有配置项，方便维护
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 数据库配置
DATABASE_URL = f"sqlite:///{BASE_DIR / 'data' / 'blog.db'}"

# 模板和静态文件目录
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# 博客基本信息
BLOG_TITLE = "谢伏特的个人网站"
BLOG_SUBTITLE = "记录学习与思考的个人空间"
BLOG_AUTHOR = "谢伏特"
BLOG_DESCRIPTION = "一个关于编程、技术与生活的个人博客。"
