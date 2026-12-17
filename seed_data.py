"""
种子数据脚本（本地开发用）

运行方式：
    python seed_data.py

功能：
- 创建数据库表
- 如果表是空的，插入示例文章和标签
- 云托管 PostgreSQL 首次启动时会自动执行同样的逻辑（见 app/seed.py）
"""
from app.database import Base, engine, SessionLocal
from app import models
from app.seed_data import seed_articles


def seed():
    """填充种子数据"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        existing = db.query(models.Article).count()
        if existing > 0:
            print(f"数据库已有 {existing} 篇文章，跳过种子数据填充。")
            return

        print("正在填充种子数据...")
        count = seed_articles(db)
        print(f"\n完成！共创建 {count} 篇文章，{db.query(models.Tag).count()} 个标签。")
    finally:
        db.close()

    print("\n现在可以运行 'python run.py' 启动博客了！")


if __name__ == "__main__":
    seed()
