"""
Markdown 渲染工具

学习要点：
- python-markdown 库将 Markdown 文本转为 HTML
- extensions 扩展了 Markdown 的功能（代码高亮、表格、目录等）
- 集中处理，方便统一管理渲染逻辑
"""
import markdown as md


def render_markdown(text: str) -> str:
    """
    将 Markdown 文本渲染为 HTML

    使用了以下扩展：
    - codehilite: 代码块语法高亮
    - fenced_code: 支持 ``` 语法的代码块
    - tables: 支持 Markdown 表格
    - toc: 自动生成目录
    - nl2br: 换行符转为 <br>
    - attr_list: 允许在元素上添加属性
    """
    extensions = [
        "codehilite",
        "fenced_code",
        "tables",
        "toc",
        "nl2br",
        "attr_list",
    ]
    extension_configs = {
        "codehilite": {"css_class": "highlight", "guess_lang": True}
    }
    html = md.markdown(text, extensions=extensions, extension_configs=extension_configs)
    return html
