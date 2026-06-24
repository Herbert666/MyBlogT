import sys, asyncio, urllib.parse
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

async def test():
    async with async_session() as db:
        # Get first tech post
        r = await db.execute(select(Post.slug, Post.title).where(Post.title.ilike("%AI%大模型%")))
        row = r.first()
        if row:
            slug, title = row
            url = f"/post/{urllib.parse.quote(slug, safe='')}"
            print(f"Title: {title}")
            print(f"Slug: {slug}")
            print(f"URL: {url}")
        
        # Get travel post
        r2 = await db.execute(select(Post.slug, Post.title).where(Post.title.ilike("%大理%不是%")))
        row2 = r2.first()
        if row2:
            slug2, title2 = row2
            url2 = f"/post/{urllib.parse.quote(slug2, safe='')}"
            print(f"\nTitle2: {title2}")
            print(f"Slug2: {slug2}")
            print(f"URL2: {url2}")

asyncio.run(test())