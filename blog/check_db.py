import sys, asyncio
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select, func

async def check():
    async with async_session() as db:
        r = await db.execute(select(func.count(Post.id)))
        print("Total posts:", r.scalar())
        r2 = await db.execute(select(Post.title, Post.slug, Post.published).limit(8))
        for t, s, p in r2.all():
            print(f"  [{p}] {s[:50]}")
        r3 = await db.execute(select(Post.slug, Post.title).where(Post.title.ilike("%大理%")))
        for s, t in r3.all():
            print(f"  DA LI: {s} -> {t[:40]}")

asyncio.run(check())