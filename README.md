# 谢伏特的个人网站

基于 **FastAPI + Jinja2 + SQLite + Markdown** 构建的个人博客网站。

## 功能特性

- 首页文章列表（分页）
- 文章详情页（Markdown 渲染 + 代码高亮）
- 标签分类与筛选
- 关于页面
- 响应式布局（支持移动端）
- 404 页面

## 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 后端框架 | FastAPI | 现代化 Python Web 框架 |
| 数据库 | SQLite + SQLAlchemy | 轻量级，零配置 |
| 模板引擎 | Jinja2 | 服务端渲染 |
| Markdown | python-markdown | 文章内容渲染 |
| 前端 | HTML5 + CSS3 + JS | 原生实现，无框架依赖 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据

```bash
python seed_data.py
```

### 3. 启动服务

```bash
python run.py
```

或使用 uvicorn：

```bash
uvicorn app.main:app --reload --port 8000
```

### 4. 访问博客

打开浏览器访问 http://localhost:8000

## 项目结构

```
personal_blog/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置
│   ├── database.py          # 数据库连接
│   ├── models.py            # 数据库模型（Article, Tag）
│   ├── schemas.py           # Pydantic 数据模型
│   ├── crud.py              # 数据库操作
│   ├── markdown_utils.py    # Markdown 渲染
│   └── routers/
│       ├── __init__.py
│       ├── articles.py      # 首页 + 文章详情
│       ├── tags.py          # 标签筛选
│       └── pages.py         # 关于页面
├── templates/
│   ├── base.html            # 基础模板（导航栏、侧边栏、页脚）
│   ├── index.html           # 首页文章列表
│   ├── article_detail.html  # 文章详情
│   ├── tag.html             # 标签筛选页
│   ├── about.html           # 关于页
│   └── 404.html             # 404 页
├── static/
│   ├── css/
│   │   ├── style.css        # 主样式
│   │   └── pygments.css     # 代码高亮样式
│   └── js/
│       └── main.js          # 交互脚本
├── data/
│   └── blog.db              # SQLite 数据库（自动生成）
├── seed_data.py             # 种子数据脚本
├── run.py                   # 启动脚本
├── requirements.txt         # Python 依赖
└── README.md
```

## 学习要点

这是一个完整的全栈项目，涵盖：

1. **FastAPI 路由设计** - APIRouter 分组、路径参数、查询参数
2. **SQLAlchemy ORM** - 模型定义、多对多关系、CRUD 操作
3. **Jinja2 模板** - 模板继承、循环、条件、过滤器
4. **Markdown 渲染** - python-markdown 扩展配置
5. **CSS 布局** - Flexbox、Grid、响应式设计、CSS 变量
6. **前端交互** - 事件监听、DOM 操作、剪贴板 API
