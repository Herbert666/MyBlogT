import sys, asyncio, urllib.request, urllib.parse
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select, func

async def diag():
    async with async_session() as db:
        r = await db.execute(select(func.count(Post.id)))
        print(f"文章总数: {r.scalar()}")
        r = await db.execute(select(Post.slug).where(Post.published == True).limit(3))
        for i, slug in enumerate(r.scalars()):
            enc = urllib.parse.quote(slug, safe="")
            url = f"http://localhost:8000/post/{enc}"
            try:
                rr = urllib.request.urlopen(url, timeout=5)
                print(f"  [{i+1}] {slug[:30]}... {rr.status} ({len(rr.read())} bytes)")
            except Exception as e:
                print(f"  [{i+1}] {slug[:30]}... FAIL: {e}")

asyncio.run(diag())