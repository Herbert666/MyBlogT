import json, markdown, re
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, Response
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Post, Profile, Subscriber
from app.render import render
from app.i18n import t
from xml.sax.saxutils import escape

router = APIRouter()


def render_md(text: str) -> str:
    md = markdown.Markdown(extensions=["fenced_code", "codehilite", "tables", "toc"])
    return md.convert(text)


def extract_toc(md_text: str) -> list:
    items = []
    for line in md_text.split("\n"):
        m = re.match(r"^(#{2,3})\s+(.+)$", line)
        if m:
            items.append({
                "level": len(m.group(1)),
                "title": m.group(2).strip(),
                "slug": re.sub(r"[^\w\u4e00-\u9fff]+", "-", m.group(2).strip()).strip("-").lower(),
            })
    return items


async def get_profile(db):
    result = await db.execute(select(Profile).where(Profile.id == 1))
    p = result.scalar_one_or_none()
    if p:
        d = p.to_dict()
        d["bio_html"] = render_md(d["bio"])
        return d
    return {}


# ---- Routes ----

@router.get("/", response_class=HTMLResponse)
async def index(request: Request, page: int = Query(1, ge=1), db: AsyncSession = Depends(get_db)):
    per_page = 10
    result = await db.execute(select(Post).where(Post.published == True).order_by(Post.created_at.desc()))
    all_posts = result.scalars().all()
    total = len(all_posts)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    start = (page - 1) * per_page
    posts = all_posts[start:start + per_page]
    profile = await get_profile(db)
    count_result = await db.execute(select(func.count(Subscriber.id)).where(Subscriber.active == True))
    subscriber_count = count_result.scalar() or 0
    # collect all tags for filter bar
    all_tags = set()
    post_dicts = []
    for p in posts:
        d = p.to_dict()
        # excerpt: first 150 chars of content, strip markdown
        text = re.sub(r"[#*>`\[\]()\-_]", "", d["content"][:200]).strip()
        d["excerpt"] = text[:150] + ("..." if len(text) > 150 else "")
        post_dicts.append(d)
        if all_posts is posts:
            for t in d["tags"]:
                all_tags.add(t.strip())
    if all_posts is not posts:
        for p in all_posts:
            for t in p.to_dict()["tags"]:
                all_tags.add(t.strip())
    # featured: latest 3
    featured = [p.to_dict() for p in all_posts[:3]]
    for f in featured:
        text = re.sub(r"[#*>`\[\]()\-_]", "", f["content"][:200]).strip()
        f["excerpt"] = text[:150] + ("..." if len(text) > 150 else "")
    return render("index.html", request, posts=post_dicts,
                  page=page, total_pages=total_pages, profile=profile,
                  subscriber_count=subscriber_count,
                  all_tags=sorted(all_tags), featured=featured)


@router.post("/subscribe")
async def subscribe(request: Request, db: AsyncSession = Depends(get_db)):
    lang = getattr(request.state, "lang", "zh-hans")
    try:
        body = await request.json()
        email = (body.get("email", "") or "").strip().lower()
    except Exception:
        return Response(content=json.dumps({"ok": False, "msg": t("subscribe_invalid", lang)}), media_type="application/json")
    if not email or "@" not in email or "." not in email:
        return Response(content=json.dumps({"ok": False, "msg": t("subscribe_invalid", lang)}), media_type="application/json")
    existing = await db.execute(select(Subscriber).where(Subscriber.email == email))
    sub = existing.scalar_one_or_none()
    if sub:
        if sub.active:
            return Response(content=json.dumps({"ok": False, "msg": t("subscribe_exists", lang)}), media_type="application/json")
        sub.active = True
        await db.commit()
        return Response(content=json.dumps({"ok": True, "msg": t("subscribe_success", lang)}), media_type="application/json")
    sub = Subscriber(email=email)
    db.add(sub)
    await db.commit()
    return Response(content=json.dumps({"ok": True, "msg": t("subscribe_success", lang)}), media_type="application/json")


@router.get("/post/{slug}", response_class=HTMLResponse)
async def post_detail(request: Request, slug: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.slug == slug))
    post = result.scalar_one_or_none()
    if not post or not post.published:
        return render("404.html", request)
    post.views = (post.views or 0) + 1
    await db.commit()
    data = post.to_dict()
    toc = extract_toc(data["content"])
    data["content"] = render_md(data["content"])
    related = []
    if data["tags"]:
        r = await db.execute(
            select(Post).where(Post.published == True, Post.id != post.id,
                               or_(*(Post.tags.ilike(f"%{t}%") for t in data["tags"])))
            .order_by(Post.created_at.desc()).limit(3)
        )
        related = [p.to_dict() for p in r.scalars().all()]
    profile = await get_profile(db)
    return render("post.html", request, post=data, toc=toc, related=related, profile=profile)


@router.get("/tags", response_class=HTMLResponse)
async def tags_page(request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.published == True).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    tag_map = {}
    for p in posts:
        d = p.to_dict()
        for tag in d["tags"]:
            tag = tag.strip()
            if tag:
                tag_map.setdefault(tag, []).append(d)
    profile = await get_profile(db)
    return render("tags.html", request, tags=sorted(tag_map.items(), key=lambda x: -len(x[1])), profile=profile)


@router.get("/search", response_class=HTMLResponse)
async def search(request: Request, q: str = "", page: int = Query(1, ge=1),
                 db: AsyncSession = Depends(get_db)):
    q = q.strip()
    per_page = 10
    all_posts = []
    if q:
        result = await db.execute(
            select(Post).where(Post.published == True, or_(Post.title.ilike(f"%{q}%"), Post.tags.ilike(f"%{q}%")))
            .order_by(Post.created_at.desc()))
        all_posts = list(result.scalars().all())
    total = len(all_posts)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    start = (page - 1) * per_page
    posts = all_posts[start:start + per_page]
    profile = await get_profile(db)
    return render("search.html", request, posts=[p.to_dict() for p in posts],
                  q=q, page=page, total_pages=total_pages, profile=profile)


@router.get("/archive", response_class=HTMLResponse)
async def archive(request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.published == True).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    groups = {}
    for p in posts:
        d = p.to_dict()
        ym = d["created_at"][:7] if d["created_at"] else "unknown"
        groups.setdefault(ym, []).append(d)
    profile = await get_profile(db)
    return render("archive.html", request, groups=sorted(groups.items(), reverse=True),
                  total=len(posts), profile=profile)


@router.get("/feed.xml", response_class=Response)
async def rss_feed(request: Request, db: AsyncSession = Depends(get_db)):
    lang = getattr(request.state, "lang", "zh-hans")
    result = await db.execute(select(Post).where(Post.published == True).order_by(Post.created_at.desc()).limit(20))
    posts = result.scalars().all()
    site_title = t("site_title", lang)
    site_desc = t("site_desc", lang)
    items = []
    for p in posts:
        d = p.to_dict()
        items.append(f"""    <item>
        <title>{escape(d['title'])}</title>
        <link>https://blog.local/post/{escape(d['slug'])}</link>
        <description>{escape(render_md(d['content'][:300]))}</description>
        <pubDate>{d['created_at']}</pubDate>
    </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
    <channel>
        <title>{escape(site_title)}</title>
        <link>https://blog.local</link>
        <description>{escape(site_desc)}</description>
{chr(10).join(items)}
    </channel>
</rss>"""
    return Response(content=xml, media_type="application/xml")


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request, db: AsyncSession = Depends(get_db)):
    profile = await get_profile(db)
    return render("about.html", request, profile=profile)
