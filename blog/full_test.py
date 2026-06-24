"""全站功能测试"""
import sys, asyncio, urllib.request, urllib.error, ssl
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post, Newsletter, Subscriber
from sqlalchemy import select, func

BASE = "http://localhost:8000"
OK_N = 0
FAIL_N = 0
results = []

def req(path):
    global OK_N, FAIL_N
    url = BASE + path
    try:
        r = urllib.request.urlopen(url, timeout=10)
        body = r.read().decode("utf-8", errors="replace")
        OK_N += 1
        results.append((True, path, r.status, len(body)))
        return body
    except Exception as e:
        FAIL_N += 1
        code = getattr(e, "code", "?")
        results.append((False, path, code, str(e)[:80]))
        return None

async def run():
    print("=" * 50)
    print("全站功能测试")
    print("=" * 50)

    # 1. 首页
    body = req("/")
    assert body, "首页FAIL"
    has_posts = "post-item" in body
    has_newsletter = "subscribe-form" in body
    has_pagination = "?page=2" in body
    print(f"  [首页] 文章列表={'Y' if has_posts else 'N'} 订阅={'Y' if has_newsletter else 'N'} 分页={'Y' if has_pagination else 'N'}")

    # 2. 文章详情
    async with async_session() as db:
        r = await db.execute(select(Post.slug).where(Post.published == True).limit(1))
        slug = r.scalar()
    import urllib.parse
    slug_enc = urllib.parse.quote(slug, safe="")
    body = req(f"/post/{slug_enc}")
    assert body, "文章详情FAIL"
    print(f"  [文章详情] 封面={'Y' if '/static/images/covers/' in body else 'N'} 灯箱={'Y' if 'lightbox' in body else 'N'} 相关={'Y' if 'related' in body else 'N'} 进度条={'Y' if 'progress-bar' in body else 'N'} 回到顶部={'Y' if 'back-to-top' in body else 'N'}")

    # 3. 搜索
    body = req("/search?q=AI")
    print(f"  [搜索] AI结果={'Y' if 'post-item' in body else 'N'}")
    body = req("/search?q=xxxxxxx12345")
    print(f"  [搜索] 空结果={'Y' if body and len(body) > 500 else 'N'}")

    # 4. 标签
    body = req("/tags")
    print(f"  [标签云] {'Y' if 'tag-' in body else 'N'}")

    # 5. 归档
    body = req("/archive")
    print(f"  [归档] {'Y' if 'archive' in body else 'N'}")

    # 6. 关于
    body = req("/about")
    print(f"  [关于] {'Y' if body and len(body) > 500 else 'N'}")

    # 7. RSS
    body = req("/feed.xml")
    print(f"  [RSS] {'Y' if '<item>' in body else 'N'}")

    # 8. 多语言
    for lang, p in [("英文","/en/"),("法文","/fr/"),("繁体","/zh-hant/"),("简体","/zh-hans/")]:
        b = req(p)
        print(f"  [{lang}] {'Y' if b else 'N'}")

    # 9. 管理员
    body = req("/admin")
    print(f"  [管理员] {'Y' if 'login' in body or 'password' in body or 'admin' in body else 'N'}")

    # 10. 404
    body = req("/no-such-page-12345")
    print(f"  [404] {'Y' if body else 'N'}")

    # 11. 第二页
    body = req("/?page=2")
    print(f"  [翻页] 第二页={'Y' if body else 'N'}")

    print("=" * 50)
    print(f"总计: OK={OK_N} FAIL={FAIL_N}")
    for ok, path, code, extra in results:
        s = "OK" if ok else "FAIL"
        print(f"  {s} {path} -> {code}")


if __name__ == "__main__":
    asyncio.run(run())