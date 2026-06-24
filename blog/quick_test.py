import sys, asyncio, urllib.parse
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

async def test():
    async with async_session() as db:
        # 取各类别各一篇
        categories = {
            "科技": "AI", "生活": "独居", "旅行": "大理",
            "美食": "火锅", "阅读": "2025", "摄影": "手机摄影",
            "设计": "设计", "职场": "职场新人", "情感": "分手",
            "影评": "肖申克", "健康": "跑步", "数码": "降噪"
        }
        for cat, kw in categories.items():
            r = await db.execute(select(Post.title, Post.slug, Post.cover_image, Post.tags, Post.created_at).where(Post.title.ilike(f"%{kw}%")))
            row = r.first()
            if row:
                title, slug, cover, tags, date = row
                print(f"[{cat}] {title}")
                print(f"  封面: {cover}")
                print(f"  标签: {tags}")
                print(f"  日期: {date.strftime('%Y-%m-%d')}")
                print(f"  链接: /post/{urllib.parse.quote(slug, safe='')}")
                print()

asyncio.run(test())