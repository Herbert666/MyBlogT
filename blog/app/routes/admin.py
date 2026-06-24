import json, asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Post, Profile, Subscriber, Newsletter
from app.auth import create_token, ADMIN_USERNAME, ADMIN_PASSWORD
from app.render import render
from app.i18n import t, DEFAULT_LANG
from app.mail import load_settings, save_settings, is_configured, send_newsletter, send_test_email

router = APIRouter()


def require_admin(request: Request) -> RedirectResponse | None:
    token = request.cookies.get("session")
    if not token:
        return RedirectResponse(url="/admin/login", status_code=303)
    from app.auth import verify_token
    username = verify_token(token)
    if not username:
        return RedirectResponse(url="/admin/login", status_code=303)
    return None


@router.get("/admin/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return render("admin/login.html", request)


@router.post("/admin/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    lang = getattr(request.state, "lang", DEFAULT_LANG)
    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        return render("admin/login.html", request, error=t("admin_login_error", lang))
    resp = RedirectResponse(url="/admin", status_code=303)
    resp.set_cookie(key="session", value=create_token(username), httponly=True, max_age=86400)
    return resp


@router.get("/admin/logout")
async def logout():
    resp = RedirectResponse(url="/", status_code=303)
    resp.delete_cookie("session")
    return resp


@router.get("/admin", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Post).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    sub_count = await db.execute(select(func.count(Subscriber.id)).where(Subscriber.active == True))
    return render("admin/dashboard.html", request, posts=[p.to_dict() for p in posts],
                  subscriber_count=sub_count.scalar() or 0)


@router.get("/admin/subscribers", response_class=HTMLResponse)
async def subscribers_list(request: Request, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Subscriber).where(Subscriber.active == True).order_by(Subscriber.subscribed_at.desc()))
    subs = result.scalars().all()
    return render("admin/subscribers.html", request, subscribers=[s.to_dict() for s in subs])


@router.post("/admin/subscriber/{sub_id}/delete")
async def delete_subscriber(request: Request, sub_id: int, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Subscriber).where(Subscriber.id == sub_id))
    sub = result.scalar_one_or_none()
    if sub:
        sub.active = False
        await db.commit()
    return RedirectResponse(url="/admin/subscribers", status_code=303)


@router.get("/admin/post/new", response_class=HTMLResponse)
async def new_post(request: Request):
    redirect = require_admin(request)
    if redirect:
        return redirect
    return render("admin/edit.html", request, post=None)


@router.get("/admin/post/{post_id}/edit", response_class=HTMLResponse)
async def edit_post(request: Request, post_id: int, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404)
    return render("admin/edit.html", request, post=post.to_dict())


@router.post("/admin/post/save")
async def save_post(
    request: Request,
    post_id: int = Form(0),
    title: str = Form(...),
    slug: str = Form(...),
    content: str = Form(...),
    tags: str = Form(""),
    cover_image: str = Form(""),
    published: bool = Form(False),
    db: AsyncSession = Depends(get_db),
):
    redirect = require_admin(request)
    if redirect:
        return redirect
    if post_id:
        result = await db.execute(select(Post).where(Post.id == post_id))
        post = result.scalar_one_or_none()
        if not post:
            raise HTTPException(status_code=404)
        post.title = title
        post.slug = slug
        post.content = content
        post.cover_image = cover_image
        post.tags = tags
        post.published = published
    else:
        post = Post(title=title, slug=slug, content=content, cover_image=cover_image, tags=tags, published=published)
        db.add(post)
    await db.commit()
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/upload")
async def upload_image(request: Request, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    form = await request.form()
    file = form.get("file")
    if not file:
        return {"error": "No file"}
    content = await file.read()
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else "png"
    if ext not in ("png", "jpg", "jpeg", "gif", "webp", "svg"):
        return {"error": "Unsupported format"}
    import os, uuid
    dir_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "uploads")
    os.makedirs(dir_path, exist_ok=True)
    filename = f"{uuid.uuid4().hex[:12]}.{ext}"
    filepath = os.path.join(dir_path, filename)
    with open(filepath, "wb") as f:
        f.write(content)
    url = f"/static/uploads/{filename}"
    return {"url": url, "markdown": f"![{filename}]({url})"}


@router.get("/admin/profile", response_class=HTMLResponse)
async def edit_profile(request: Request, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Profile).where(Profile.id == 1))
    profile = result.scalar_one_or_none()
    return render("admin/profile.html", request, profile=profile.to_dict() if profile else {})


@router.post("/admin/profile/save")
async def save_profile(
    request: Request,
    name: str = Form(""),
    title: str = Form(""),
    company: str = Form(""),
    location: str = Form(""),
    email: str = Form(""),
    github: str = Form(""),
    linkedin: str = Form(""),
    twitter: str = Form(""),
    website: str = Form(""),
    skills: str = Form(""),
    bio: str = Form(""),
    avatar: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Profile).where(Profile.id == 1))
    profile = result.scalar_one_or_none()
    if not profile:
        profile = Profile(id=1)
        db.add(profile)
    profile.name = name
    profile.title = title
    profile.company = company
    profile.location = location
    profile.email = email
    profile.github = github
    profile.linkedin = linkedin
    profile.twitter = twitter
    profile.website = website
    profile.skills = skills
    profile.bio = bio
    profile.avatar = avatar
    await db.commit()
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/post/{post_id}/delete")
async def delete_post(request: Request, post_id: int, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if post:
        await db.delete(post)
        await db.commit()
    return RedirectResponse(url="/admin", status_code=303)


# ---- Newsletter ----

@router.get("/admin/newsletter", response_class=HTMLResponse)
async def newsletter_list(request: Request, db: AsyncSession = Depends(get_db)):
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Newsletter).order_by(Newsletter.id.desc()))
    newsletters = result.scalars().all()
    count_result = await db.execute(select(func.count(Subscriber.id)).where(Subscriber.active == True))
    sub_count = count_result.scalar() or 0
    return render("admin/newsletter.html", request, newsletters=[n.to_dict() for n in newsletters],
                  subscriber_count=sub_count, smtp_ok=is_configured())


@router.post("/admin/newsletter/send")
async def newsletter_send(
    request: Request,
    title: str = Form(...),
    content: str = Form(""),
    send_type: str = Form("now"),
    db: AsyncSession = Depends(get_db),
):
    redirect = require_admin(request)
    if redirect:
        return redirect
    lang = getattr(request.state, "lang", DEFAULT_LANG)

    if not content.strip():
        return render("admin/newsletter.html", request, newsletters=[], subscriber_count=0,
                      smtp_ok=is_configured(), error=t("newsletter_error_empty", lang))

    # Save newsletter record
    n = Newsletter(title=title, content=content)
    db.add(n)
    await db.commit()
    await db.refresh(n)

    if send_type != "now":
        # Draft mode - saved but not sent
        return RedirectResponse(url="/admin/newsletter", status_code=303)

    # Send via SMTP
    count_result = await db.execute(select(func.count(Subscriber.id)).where(Subscriber.active == True))
    total = count_result.scalar() or 0
    if total == 0:
        n.recipient_count = 0
        await db.commit()
        return render("admin/newsletter.html", request, newsletters=[],
                      subscriber_count=0, smtp_ok=is_configured(),
                      error=t("newsletter_error_no_subs", lang))

    result = await db.execute(select(Subscriber).where(Subscriber.active == True))
    subs = result.scalars().all()
    emails = [s.email for s in subs]

    # Build HTML email from markdown
    import markdown
    html_body = markdown.markdown(content, extensions=["fenced_code", "tables"])
    full_html = f"""<!DOCTYPE html>
<html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:600px;margin:0 auto;padding:20px;color:#1a1a1a;line-height:1.7;">
<div style="border-bottom:2px solid #f59e0b;padding-bottom:12px;margin-bottom:24px;">
<img src="https://blog.local/static/logo.svg" height="28" alt="明远小馆">
</div>
{html_body}
<div style="border-top:1px solid #e8e8e8;padding-top:16px;margin-top:32px;font-size:0.82rem;color:#7a7a7a;">
<p>You're receiving this because you subscribed to 明远小馆.</p>
</div></body></html>"""

    success, msg, sent = await asyncio.to_thread(send_newsletter, title, full_html, emails)
    n.sent_at = datetime.now(timezone.utc)
    n.recipient_count = sent
    await db.commit()
    return render("admin/newsletter.html", request, newsletters=[n.to_dict()],
                  subscriber_count=total, smtp_ok=is_configured(),
                  send_result={"ok": success, "msg": msg})


@router.get("/admin/smtp", response_class=HTMLResponse)
async def smtp_settings(request: Request):
    redirect = require_admin(request)
    if redirect:
        return redirect
    settings = load_settings()
    return render("admin/smtp.html", request, settings=settings)


@router.post("/admin/smtp/save")
async def smtp_settings_save(
    request: Request,
    host: str = Form(""),
    port: int = Form(587),
    user: str = Form(""),
    password: str = Form(""),
    from_name: str = Form(""),
    from_email: str = Form(""),
    use_tls: bool = Form(False),
):
    redirect = require_admin(request)
    if redirect:
        return redirect
    save_settings({
        "host": host.strip(),
        "port": port,
        "user": user.strip(),
        "password": password,
        "from_name": from_name.strip(),
        "from_email": from_email.strip(),
        "use_tls": use_tls,
    })
    return RedirectResponse(url="/admin/smtp", status_code=303)


@router.post("/admin/smtp/test")
async def smtp_test(request: Request):
    redirect = require_admin(request)
    if redirect:
        return redirect
    success, msg = send_test_email()
    lang = getattr(request.state, "lang", DEFAULT_LANG)
    settings = load_settings()
    return render("admin/smtp.html", request, settings=settings, test_result={"ok": success, "msg": msg})


@router.post("/admin/newsletter/{post_id}/notify")
async def notify_subscribers(post_id: int, request: Request, db: AsyncSession = Depends(get_db)):
    """Send a notification about a new post to all subscribers."""
    redirect = require_admin(request)
    if redirect:
        return redirect
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post or not post.published:
        return JSONResponse({"ok": False, "msg": "Post not found or not published"})
    count_result = await db.execute(select(func.count(Subscriber.id)).where(Subscriber.active == True))
    total = count_result.scalar() or 0
    if total == 0:
        return JSONResponse({"ok": False, "msg": "No subscribers"})
    sub_result = await db.execute(select(Subscriber).where(Subscriber.active == True))
    subs = sub_result.scalars().all()
    emails = [s.email for s in subs]
    import markdown
    summary = post.content[:500] + "..." if len(post.content) > 500 else post.content
    html_body = markdown.markdown(summary, extensions=["fenced_code"])
    full_html = f"""<!DOCTYPE html>
<html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:600px;margin:0 auto;padding:20px;color:#1a1a1a;line-height:1.7;">
<div style="border-bottom:2px solid #f59e0b;padding-bottom:12px;margin-bottom:24px;">
<img src="https://blog.local/static/logo.svg" height="28" alt="明远小馆">
</div>
<h1 style="font-size:1.4rem;font-weight:700;margin:0 0 8px;">{post.title}</h1>
{html_body}
<p><a href="https://blog.local/post/{post.slug}" style="display:inline-block;padding:10px 24px;background:#f59e0b;color:#fff;text-decoration:none;border-radius:6px;font-weight:600;">Read full post →</a></p>
<div style="border-top:1px solid #e8e8e8;padding-top:16px;margin-top:32px;font-size:0.82rem;color:#7a7a7a;">
<p>You're receiving this because you subscribed to 明远小馆.</p>
</div></body></html>"""
    success, msg, sent = await asyncio.to_thread(send_newsletter, f"[明远小馆] {post.title}", full_html, emails)
    # Save a newsletter record for this notification
    n = Newsletter(title=f"[文章推送] {post.title}", content=post.content[:200])
    n.sent_at = datetime.now(timezone.utc)
    n.recipient_count = len(emails)
    db.add(n)
    await db.commit()
    return JSONResponse({"ok": success, "msg": msg, "sent": sent})
