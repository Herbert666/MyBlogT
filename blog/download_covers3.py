"""用 picsum.photos 按分类下载封面"""
import sys, asyncio, os, urllib.request, ssl
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

ssl._create_default_https_context = ssl._create_unverified_context

COVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "covers")
os.makedirs(COVER_DIR, exist_ok=True)

CATEGORY_SEEDS = {
    "技术": "tech-programming", "AI": "artificial-intelligence", "Python": "python-coding",
    "云原生": "cloud-native", "架构与设计": "software-architecture", "数据库与性能": "database",
    "DevOps": "devops-tools", "运维与安全": "cyber-security", "前沿技术": "future-tech",
    "生活感悟": "life-philosophy", "极简生活": "minimalist", "习惯与效率": "morning-routine",
    "日常美好": "peaceful-moment", "创作": "creative-writing", "北京故事": "beijing-hutong",
    "旅行": "travel-adventure", "大理·云南": "dali-yunnan", "出境游": "japan-travel",
    "国内旅行": "china-travel", "美食": "delicious-food", "烹饪": "home-cooking",
    "中国味道": "chinese-cuisine", "厨房知识": "kitchen-tips", "食物与情感": "comfort-food",
    "读书": "reading-books", "阅读方法": "deep-reading", "阅读工具": "note-taking",
    "文学阅读": "literature", "读书生活": "bookstore", "阅读载体": "kindle-ebook",
    "摄影": "photography-art", "设计": "design-thinking", "配色与字体": "color-typography",
    "设计文化": "japanese-design", "职场": "career-growth", "情感关系": "relationship-love",
    "人际关系": "friends", "电影": "cinema-film", "健康": "healthy-life", "数码": "tech-gadgets",
}

# 已下载成功的图片不重复下载
async def run():
    async with async_session() as db:
        r = await db.execute(select(Post).order_by(Post.id))
        posts = r.scalars().all()

    downloaded = {}
    for category, seed in CATEGORY_SEEDS.items():
        local_name = f"cat_{category}.jpg"
        local_path = os.path.join(COVER_DIR, local_name)
        if os.path.exists(local_path):
            downloaded[category] = local_name
            continue
        url = f"https://picsum.photos/seed/{seed}/800/400"
        try:
            urllib.request.urlretrieve(url, local_path)
            downloaded[category] = local_name
            print(f"  [OK] {category}")
        except Exception as e:
            print(f"  [FAIL] {category}: {e}")

    # 更新数据库
    fallback_name = downloaded.get("生活感悟", "cat_生活感悟.jpg")
    # 如果生活感悟也没下载到，用第一个可用的
    if not fallback_name or not os.path.exists(os.path.join(COVER_DIR, fallback_name)):
        available = [n for n in downloaded.values() if n]
        fallback_name = available[0] if available else None
    
    async with async_session() as db:
        updated = 0
        for post in posts:
            parts = [t.strip() for t in post.tags.split(",") if t.strip()]
            primary = parts[0] if parts else "生活感悟"
            local_name = downloaded.get(primary)
            if local_name:
                post.cover_image = f"/static/images/covers/{local_name}"
            elif fallback_name:
                post.cover_image = f"/static/images/covers/{fallback_name}"
            else:
                continue
            updated += 1
        await db.commit()
        print(f"\n已更新 {updated}/{len(posts)} 篇文章的封面")
    
    # 验证
    async with async_session() as db:
        r = await db.execute(select(Post).order_by(Post.id))
        posts = r.scalars().all()
        print("示例封面路径:")
        for p in posts[:5]:
            print(f"  ID {p.id}: {p.cover_image}")

asyncio.run(run())