"""
启动脚本

本地开发：
    python run.py            # 开发模式，自动热重载
    python run.py --no-reload # 无热重载

云托管（容器）：
    uvicorn app.main:app --host 0.0.0.0 --port $PORT
    或 python run.py --no-reload

环境变量：
    PORT      监听端口，云托管会注入，默认 8000
    HOST      监听地址，默认 0.0.0.0
    RELOAD    true/false，是否热重载；云端默认 false
"""
import os
import sys

import uvicorn

host = os.getenv("HOST", "0.0.0.0")
port = int(os.getenv("PORT", "8000"))

# 是否热重载：命令行参数优先，其次环境变量，最后按是否在容器里判断
if "--no-reload" in sys.argv:
    reload = False
elif "--reload" in sys.argv:
    reload = True
else:
    reload = os.getenv("RELOAD", "").strip().lower() in ("1", "true", "yes", "on")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        # 云托管环境：只保留 1 个 worker；日志输出到 stdout 由平台采集
        log_level=os.getenv("LOG_LEVEL", "info"),
    )
