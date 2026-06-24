"""Fix 198 posts: unique covers, correct tags, randomized dates."""
import sys, asyncio, random, os, re
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session, init_db
from app.models import Post
from sqlalchemy import select

COVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "covers")
os.makedirs(COVER_DIR, exist_ok=True)

now = datetime.now(timezone.utc)
two_years_ago = now - timedelta(days=730)

# Category-specific gradient color schemes for SVG covers
CAT_COLORS = {
    "tech":       ("#1a1a2e", "#16213e", "#0f3460", "💻"),
    "lifestyle":  ("#fef3c7", "#fde68a", "#fcd34d", "☕"),
    "travel":     ("#dbeafe", "#bfdbfe", "#93c5fd", "✈️"),
    "food":       ("#fce7f3", "#fbcfe8", "#f9a8d4", "🍜"),
    "reading":    ("#f0fdf4", "#dcfce7", "#bbf7d0", "📚"),
    "photo":      ("#fefce8", "#fef9c3", "#fef08a", "📷"),
    "design":     ("#f5f3ff", "#ede9fe", "#ddd6fe", "🎨"),
    "career":     ("#ecfdf5", "#d1fae5", "#a7f3d0", "💼"),
    "love":       ("#fdf2f8", "#fce7f3", "#fbcfe8", "❤️"),
    "film":       ("#eff6ff", "#dbeafe", "#bfdbfe", "🎬"),
    "health":     ("#f0fdf4", "#dcfce7", "#86efac", "💪"),
    "gadget":     ("#f8fafc", "#e2e8f0", "#cbd5e1", "📱"),
}


def make_svg(title: str, category: str, post_id: int) -> str:
    """Generate a unique SVG cover image for a post."""
    c1, c2, c3, icon = CAT_COLORS.get(category, CAT_COLORS["lifestyle"])
    # Use post_id as seed for slight color variation
    rng = random.Random(post_id)
    angle = rng.randint(130, 230)
    words = re.split(r"[，,：:\s]+", title)
    kw = words[0] if words else title[:2]
    if len(kw) > 6:
        kw = kw[:6]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{c1}"/>
      <stop offset="50%" style="stop-color:{c2}"/>
      <stop offset="100%" style="stop-color:{c3}"/>
    </linearGradient>
  </defs>
  <rect width="800" height="400" fill="url(#bg)"/>
  <text x="400" y="180" text-anchor="middle" font-size="64" fill="#ffffff" opacity="0.25">{icon}</text>
  <text x="400" y="240" text-anchor="middle" font-family="sans-serif" font-size="32" font-weight="700" fill="#ffffff" opacity="0.9">{kw}</text>
  <text x="400" y="280" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#ffffff" opacity="0.5">{category}</text>
</svg>"""


# Tag cleaning: ensure consistent comma-separated format
def clean_tags(tags_str: str) -> str:
    parts = [t.strip() for t in tags_str.split(",") if t.strip()]
    seen = set()
    result = []
    for t in parts:
        if t not in seen:
            seen.add(t)
            result.append(t)
    return ",".join(result)


async def fix():
    await init_db()
    async with async_session() as db:
        result = await db.execute(select(Post).order_by(Post.id))
        posts = result.scalars().all()
        print(f"Found {len(posts)} posts to fix...")

        # Create a pool of random dates over 2 years
        date_pool = []
        for i in range(len(posts) * 2):
            d = two_years_ago + timedelta(days=random.randint(0, 730))
            # Weight toward recent months (more posts in last 3 months)
            if d > (now - timedelta(days=90)):
                date_pool.extend([d] * 3)
            elif d > (now - timedelta(days=180)):
                date_pool.extend([d] * 2)
            else:
                date_pool.append(d)
        random.shuffle(date_pool)

        for i, post in enumerate(posts):
            # 1. Generate unique cover
            svg_content = make_svg(post.title, post.tags.split(",")[0] if post.tags else "lifestyle", post.id)
            cover_path = os.path.join(COVER_DIR, f"post_{post.id}.svg")
            with open(cover_path, "w", encoding="utf-8") as f:
                f.write(svg_content)
            post.cover_image = f"/static/images/covers/post_{post.id}.svg"

            # 2. Fix tags
            post.tags = clean_tags(post.tags)

            # 3. Randomize date
            assigned_date = date_pool.pop()
            assigned_date = assigned_date.replace(
                hour=random.randint(7, 22),
                minute=random.randint(0, 59),
                second=0, microsecond=0
            )
            post.created_at = assigned_date
            post.updated_at = assigned_date

            if (i + 1) % 20 == 0:
                print(f"  Fixed {i + 1}/{len(posts)} posts...")
                await db.flush()

        await db.commit()
        print(f"\nDone! Fixed {len(posts)} posts.")

        # Print tag statistics
        from sqlalchemy import func
        # Collect all tags
        tag_count = {}
        for post in posts:
            if post.tags:
                for t in post.tags.split(","):
                    t = t.strip()
                    if t:
                        tag_count[t] = tag_count.get(t, 0) + 1
        
        print(f"\nTag statistics ({len(tag_count)} unique tags):")
        for tag, count in sorted(tag_count.items(), key=lambda x: -x[1])[:30]:
            print(f"  {tag}: {count} posts")

        # Print date distribution
        dates = [p.created_at for p in posts if p.created_at]
        if dates:
            min_d = min(dates).strftime("%Y-%m-%d")
            max_d = max(dates).strftime("%Y-%m-%d")
            print(f"\nDate range: {min_d} to {max_d}")
            # Count by month
            month_counts = {}
            for d in dates:
                ym = d.strftime("%Y-%m")
                month_counts[ym] = month_counts.get(ym, 0) + 1
            print("Posts per month:")
            for ym in sorted(month_counts.keys()):
                bar = "#" * month_counts[ym]
                print(f"  {ym}: {bar} ({month_counts[ym]})")


if __name__ == "__main__":
    asyncio.run(fix())