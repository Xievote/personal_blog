"""
种子数据脚本

运行方式：
    python seed_data.py

功能：
- 创建数据库表
- 插入示例文章和标签
- 方便快速体验博客效果
"""
from app.database import Base, engine, SessionLocal
from app import models, crud


def seed():
    """填充种子数据"""
    # 1. 创建所有表
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # 检查是否已有数据
    existing = db.query(models.Article).count()
    if existing > 0:
        print(f"数据库已有 {existing} 篇文章，跳过种子数据填充。")
        print("如需重新填充，请删除 data/blog.db 文件后再运行。")
        db.close()
        return

    print("正在填充种子数据...")

    # ============================================================
    # 示例文章数据
    # ============================================================
    articles_data = [
        {
            "title": "从零开始搭建个人博客",
            "summary": "使用 FastAPI + Jinja2 + SQLite 从零搭建一个功能完整的个人博客网站，记录整个开发过程。",
            "tags": ["FastAPI", "Python", "Web开发"],
            "cover_image": "",
            "content": """# 从零开始搭建个人博客

## 为什么要有自己的博客？

在技术博客平台上写文章虽然方便，但你永远不知道平台什么时候会关停。
拥有一个自己的博客，意味着：

- **完全掌控**：内容、样式、域名都是你的
- **技术成长**：全栈开发的最佳练手项目
- **知识沉淀**：把学过的东西整理输出，是最好的复习

## 技术选型

| 组件 | 选择 | 理由 |
|------|------|------|
| 后端框架 | FastAPI | 现代化、高性能、自动文档 |
| 数据库 | SQLite | 轻量级、零配置、适合个人项目 |
| 模板引擎 | Jinja2 | Python 生态最成熟的模板引擎 |
| Markdown | python-markdown | 专注写作，自动渲染为 HTML |

## 项目结构

```
personal_blog/
├── app/              # 后端代码
│   ├── main.py       # 应用入口
│   ├── models.py     # 数据库模型
│   ├── crud.py       # 数据操作
│   └── routers/      # 路由
├── templates/        # HTML 模板
├── static/           # 静态资源
└── data/             # 数据库文件
```

## 核心代码示例

```python
from fastapi import FastAPI

app = FastAPI(title="谢伏特的个人网站")

@app.get("/")
def index():
    return {"message": "Hello, World!"}
```

就这么简单，一个 API 就跑起来了。

## 总结

搭建个人博客是一个非常好的全栈入门项目。它麻雀虽小，五脏俱全：
- 后端 API 设计
- 数据库建模
- 前端模板渲染
- 静态资源管理
- Markdown 处理

> "最好的学习方式就是动手做。" — 谢伏特

后续我还会继续完善这个博客，加入评论系统、搜索功能等。敬请期待！
""",
        },
        {
            "title": "Python 装饰器完全指南",
            "summary": "深入理解 Python 装饰器的原理与用法，从基础到高级，一篇搞懂。",
            "tags": ["Python", "编程基础"],
            "cover_image": "",
            "content": """# Python 装饰器完全指南

## 什么是装饰器？

装饰器（Decorator）是 Python 中一种**在运行时动态修改函数行为**的机制。

简单说：**装饰器是一个接受函数并返回新函数的函数。**

```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print("函数执行前")
        result = func(*args, **kwargs)
        print("函数执行后")
        return result
    return wrapper

@my_decorator
def say_hello(name):
    print(f"Hello, {name}!")

say_hello("谢伏特")
# 输出：
# 函数执行前
# Hello, 谢伏特!
# 函数执行后
```

## 常见应用场景

### 1. 计时装饰器

```python
import time

def timer(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} 执行耗时: {end - start:.4f}s")
        return result
    return wrapper

@timer
def slow_function():
    time.sleep(1)
    print("done")
```

### 2. 带参数的装饰器

```python
def repeat(n):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(n):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def greet():
    print("Hi!")
```

## 总结

装饰器是 Python 的利器，理解了它，你就能看懂很多框架源码了。
""",
        },
        {
            "title": "CSS Flexbox 布局实战",
            "summary": "掌握 Flexbox 布局，轻松实现各种响应式页面效果。",
            "tags": ["CSS", "Web开发", "前端"],
            "cover_image": "",
            "content": """# CSS Flexbox 布局实战

## Flexbox 是什么？

Flexbox（弹性盒子布局）是 CSS3 提供的一种**一维布局模型**。
它让复杂的布局变得简单，特别适合：

- 居中元素
- 等高列
- 自适应排列
- 导航栏布局

## 基本概念

```
┌─────────────────────────────────┐
│           Flex Container        │
│  ┌──────┐ ┌──────┐ ┌──────┐    │
│  │ Item │ │ Item │ │ Item │    │
│  └──────┘ └──────┘ └──────┘    │
│         Main Axis ─────────>    │
└─────────────────────────────────┘
```

## 核心属性

```css
.container {
    display: flex;
    justify-content: center;   /* 主轴对齐 */
    align-items: center;        /* 交叉轴对齐 */
    flex-direction: row;        /* 排列方向 */
    flex-wrap: wrap;            /* 是否换行 */
    gap: 20px;                  /* 间距 */
}
```

## 实战：完美居中

```css
.parent {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
}
```

三行代码，搞定过去需要几十行 CSS 才能实现的居中效果！

## 总结

Flexbox 是现代 CSS 布局的基础，掌握它后，90% 的布局需求都能轻松解决。
""",
        },
        {
            "title": "SQLAlchemy ORM 入门教程",
            "summary": "学习如何用 SQLAlchemy ORM 优雅地操作数据库，告别手写 SQL。",
            "tags": ["Python", "数据库", "FastAPI"],
            "cover_image": "",
            "content": """# SQLAlchemy ORM 入门教程

## 什么是 ORM？

ORM（Object-Relational Mapping）是**对象关系映射**。
简单说：**用 Python 对象操作数据库表**，不用写 SQL。

```python
# 不用 ORM（手写 SQL）
cursor.execute("SELECT * FROM articles WHERE id = 1")

# 用 ORM（Python 对象操作）
article = db.query(Article).filter(Article.id == 1).first()
```

## 定义模型

```python
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    content = Column(Text)
```

每个继承 `Base` 的类就是一张表，每个属性就是一列。

## CRUD 操作

### 创建
```python
article = Article(title="Hello", content="World")
db.add(article)
db.commit()
```

### 查询
```python
# 查全部
articles = db.query(Article).all()

# 条件查询
article = db.query(Article).filter(Article.title == "Hello").first()
```

### 更新
```python
article.title = "Updated"
db.commit()
```

### 删除
```python
db.delete(article)
db.commit()
```

## 总结

ORM 让数据库操作变得优雅、安全、可维护。
是 Python 后端开发必备技能。
""",
        },
        {
            "title": "Markdown 写作完全指南",
            "summary": "学会 Markdown，让写作回归纯粹。这是一份从入门到精通的完整指南。",
            "tags": ["工具", "写作"],
            "cover_image": "",
            "content": """# Markdown 写作完全指南

## 什么是 Markdown？

Markdown 是一种**轻量级标记语言**，用简单的符号来表达排版格式。
它让你专注于**内容**，而不是排版。

## 基础语法

### 标题
```markdown
# 一级标题
## 二级标题
### 三级标题
```

### 强调
```markdown
**粗体**
*斜体*
~~删除线~~
```

### 列表
```markdown
- 无序列表项
- 无序列表项

1. 有序列表项
2. 有序列表项
```

### 链接与图片
```markdown
[链接文字](https://example.com)
![图片描述](image.png)
```

### 代码
```markdown
`行内代码`

~~~python
def hello():
    print("Hello, World!")
~~~
```

### 表格
```markdown
| 名称 | 类型 | 说明 |
|------|------|------|
| FastAPI | 后端 | Python 框架 |
| Jinja2 | 前端 | 模板引擎 |
```

### 引用
```markdown
> 这是一段引用文字
> 可以有多行
```

## 总结

Markdown 简洁、高效，是技术写作的标准格式。
学会它，你会爱上写作的。
""",
        },
        {
            "title": "HTTP 协议基础与 RESTful API 设计",
            "summary": "理解 HTTP 协议的工作原理，学习如何设计规范的 RESTful API。",
            "tags": ["Web开发", "Python", "FastAPI"],
            "cover_image": "",
            "content": """# HTTP 协议基础与 RESTful API 设计

## HTTP 协议是什么？

HTTP（HyperText Transfer Protocol）是万维网通信的基础协议。
每次你打开网页，就是一次 HTTP 请求-响应过程。

```
客户端 (浏览器)                    服务器
    |                                |
    | ---- GET /articles HTTP/1.1 --> |
    |                                |
    | <-- HTTP/1.1 200 OK           |
    |     [{ "id": 1, ... }]        |
    |                                |
```

## HTTP 方法（动词）

| 方法 | 用途 | 幂等 | 安全 |
|------|------|------|------|
| GET | 获取资源 | 是 | 是 |
| POST | 创建资源 | 否 | 否 |
| PUT | 完整更新 | 是 | 否 |
| PATCH | 部分更新 | 否 | 否 |
| DELETE | 删除资源 | 是 | 否 |

## RESTful API 设计原则

```
GET    /api/articles        # 获取文章列表
GET    /api/articles/1      # 获取单篇文章
POST   /api/articles        # 创建文章
PUT    /api/articles/1      # 更新文章
DELETE /api/articles/1      # 删除文章
```

**好的 API 设计让接口自解释。**

## 状态码

- `200` - 成功
- `201` - 创建成功
- `400` - 请求错误
- `404` - 未找到
- `500` - 服务器错误

## 总结

理解 HTTP 协议和 RESTful 设计是 Web 开发的基础。
""",
        },
    ]

    # 插入文章
    for data in articles_data:
        article = crud.create_article(
            db=db,
            title=data["title"],
            summary=data["summary"],
            content=data["content"],
            cover_image=data.get("cover_image", ""),
            is_published=True,
            tags=data["tags"],
        )
        print(f"  + 文章: {article.title}")

    # 统计
    article_count = db.query(models.Article).count()
    tag_count = db.query(models.Tag).count()
    db.close()

    print(f"\n完成！共创建 {article_count} 篇文章，{tag_count} 个标签。")
    print(f"数据库位置: data/blog.db")
    print(f"\n现在可以运行 'python run.py' 启动博客了！")


if __name__ == "__main__":
    seed()
