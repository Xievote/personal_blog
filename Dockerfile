# ===== 基础镜像 =====
FROM python:3.11-slim

# ===== 元数据 =====
LABEL maintainer="18567356872@163.com"

# ===== Python 环境变量 =====
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# ===== 工作目录 =====
WORKDIR /personal_blog

# ===== 安装依赖（利用层缓存）=====
# psycopg[binary] 自带预编译的 libpq，无需系统装 gcc / postgresql 客户端
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ===== 复制应用代码 =====
COPY . .

# ===== 创建非 root 用户（安全加固）=====
RUN groupadd -r appuser && useradd -r -g appuser appuser \
    && chown -R appuser:appuser /personal_blog
USER appuser

# ===== 声明端口（文档性质，实际以云托管注入的 PORT 为准）=====
ENV PORT=8000
EXPOSE 8000

# ===== 健康检查（云托管以端口监听 + /health 就绪为准）=====
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen('http://localhost:%s/health' % os.getenv('PORT','8000'))" || exit 1

# ===== 启动命令（exec 格式，信号能正确传递）=====
# 用 uvicorn 直接启动，读取云托管注入的 PORT
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
