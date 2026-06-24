import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "blog_data", "blog.db")
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        yield session


async def init_db():
    async with engine.begin() as conn:
        from app.models import Post, Profile
        await conn.run_sync(Base.metadata.create_all)
        try:
            await conn.execute(text("ALTER TABLE posts ADD COLUMN views INTEGER DEFAULT 0"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE profile ADD COLUMN company VARCHAR DEFAULT ''"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE profile ADD COLUMN location VARCHAR DEFAULT ''"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE posts ADD COLUMN cover_image VARCHAR DEFAULT ''"))
        except Exception:
            pass
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(select(Profile).where(Profile.id == 1))
        if not result.scalar_one_or_none():
            profile = Profile(id=1,
                name="陈明远",
                title="独立创作者 / 生活记录者",
                company="自由职业",
                location="北京",
                email="hello@mingyuan.space",
                github="",
                linkedin="",
                twitter="",
                website="",
                skills="摄影,写作,烹饪,阅读,旅行,电影,咖啡,设计",
                avatar="",
                bio="""### 关于我

在北京生活了十年，依然会在某个胡同拐角发现惊喜。

一个喜欢拍照、做饭、读书、看电影的普通人。做过几年设计，现在做独立创作。相信生活里的小事都值得被认真记录。

### 现在在做的事

- **拍照** — 用镜头记录北京四季，专注街头摄影和日常风景
- **写字** — 记录生活中的观察和思考，慢下来才能看见更多
- **做饭** — 从煮泡面到做一桌菜，厨房是最治愈的空间

### 关于这个博客

这里不聊技术，不谈风口。只想分享真实的生活——去过的咖啡馆、读过的书、看过的电影、走过的路，以及那些平凡日子里闪光的小瞬间。

如果你也在北京，或者也喜欢慢节奏的生活，欢迎常来坐坐。
""",
            )
            session.add(profile)
            await session.commit()
