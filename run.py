"""
启动脚本

运行方式：
    python run.py

或使用 uvicorn 直接启动（开发模式，支持热重载）：
    uvicorn app.main:app --reload --port 8000
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 代码修改后自动重启
    )
