"""只更新数据库封面路径为本地文件"""
import sys, asyncio
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

CATEGORIES = [
    "技术","AI","Python","云原生","架构与设计","数据库与性能","DevOps",
    "运维与安全","前沿技术","生活感悟","极简生活","习惯与效率","日常美好",
    "创作","北京故事","旅行","大理·云南","出境游","国内旅行","美食","烹饪",
    "中国味道","厨房知识","食物与情感","读书","阅读方法","阅读工具","文学阅读",
    "读书生活","阅读载体","摄影","设计","配色与字体","设计文化","职场",
    "情感关系","人际关系","电影","健康","数码",
]

async def run():
    async with async_session() as db:
        r = await db.execute(select(Post).order_by(Post.id))
        posts = r.scalars().all()
        
        for post in posts:
            parts = [t.strip() for t in post.tags.replace("，", ",").split(",") if t.strip()]
            primary = parts[0] if parts else "生活感悟"
            cat_name = primary if primary in CATEGORIES else "生活感悟"
            post.cover_image = f"/static/images/covers/cat_{cat_name}.jpg"
        
        await db.commit()
        print(f"已更新 {len(posts)} 篇文章封面路径")
    
    # 验证
    async with async_session() as db:
        r = await db.execute(select(Post).order_by(Post.id))
        posts = r.scalars().all()
        print("示例:")
        for p in posts[:5]:
            print(f"  ID {p.id}: {p.cover_image}")

asyncio.run(run())