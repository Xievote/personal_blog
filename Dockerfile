# ===== 基础镜像 =====
FROM python:3.11-slim

# ===== 元数据 =====
LABEL maintainer="18567356872@163.com"

# ===== Python 环境变量 =====
# 不生成 .pyc 字节码文件，减少磁盘IO
ENV PYTHONDONTWRITEBYTECODE=1
# 关闭输出缓冲，确保日志实时输出到 docker logs
ENV PYTHONUNBUFFERED=1

# ===== 工作目录 =====
WORKDIR /personal_blog

# ===== 安装依赖（利用层缓存）=====
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ===== 复制应用代码 =====
COPY . .

# ===== 创建非 root 用户（安全加固）=====
RUN groupadd -r appuser && useradd -r -g appuser appuser \
    && chown -R appuser:appuser /personal_blog
USER appuser

# ===== 声明端口（文档性质）=====
EXPOSE 8000

# ===== 健康检查 =====
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# ===== 启动命令（exec 格式，信号能正确传递）=====
CMD ["python", "run.py"]