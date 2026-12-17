"""
数据库连接与会话管理

学习要点：
- SQLAlchemy 是 Python 最流行的 ORM 框架
- ORM 让我们用 Python 对象操作数据库，不用手写 SQL
- Session 是与数据库交互的"工作单元"
- 同一套代码兼容 SQLite（本地）与 PostgreSQL（云托管）
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import DATABASE_URL, USE_POSTGRES, PG_SSLMODE

# 数据库引擎参数：
# - SQLite：check_same_thread=False 允许在多线程中使用（FastAPI 是异步多线程的）
# - PostgreSQL（psycopg3）：pool_pre_ping 断线重连，pool_recycle 定期回收长期连接，
#   避免云托管实例缩容 / PG 服务端断开连接后拿到失效连接
if USE_POSTGRES:
    # connect_timeout 让连不上数据库时快速失败（启动钩子会重试）
    connect_args = {"connect_timeout": 10}
    if PG_SSLMODE:
        connect_args["sslmode"] = PG_SSLMODE
    engine = create_engine(
        DATABASE_URL,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=300,     # 5 分钟回收连接，小于 PG 服务端空闲超时
        pool_size=5,          # 单实例 0.5 核 1G，5 个常驻连接足够
        max_overflow=5,
        echo=False,
    )
else:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False,  # 设为 True 可以看到 SQL 日志，方便调试
    )

# SessionLocal：每次请求创建一个独立的数据库会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base：所有数据模型的基类，继承它的类会自动映射到数据库表
Base = declarative_base()


def get_db():
    """
    数据库会话依赖注入

    FastAPI 的依赖注入系统会调用这个函数，
    把 db 传给路由函数，请求结束后自动关闭连接。

    用法：
        @app.get("/")
        def index(db: Session = Depends(get_db)):
            articles = db.query(Article).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
