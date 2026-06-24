---
name: personal-blog
description: FastAPI + SQLAlchemy async + SQLite personal blog with Jinja2 templates, i18n (zh-hans/zh-hant/en/fr), warm amber-on-white design. Routes, models, CSS conventions, i18n pattern.
license: MIT
compatibility: opencode
metadata:
  framework: fastapi
  database: sqlite-async
  i18n: 4-languages
  design: ali-abdaal-inspired
---

# Personal Blog — 明远小馆

## Tech Stack
- **Framework**: FastAPI (async), SQLAlchemy async + aiosqlite, Jinja2 templates
- **Start**: `python run.py` → `0.0.0.0:8000`, SQLite at `blog_data/blog.db`
- **Auth**: session cookie via itsdangerous, default `admin / admin123`

## Directory Structure
```
blog/
  app/
    main.py           # FastAPI app, middleware
    database.py       # SQLite engine, init_db()
    models.py         # Post + Profile SQLAlchemy models
    auth.py           # Session cookie auth
    i18n.py           # Translation loader + helpers
    render.py         # Template rendering with _() injection
    lang_dep.py       # FastAPI dependency for lang context
    routes/
      blog.py         # Public: /, /post/{slug}, /tags, /search, /archive, /feed.xml, /about
      admin.py        # Admin: /admin/login, /admin, /admin/post/*, /admin/profile/*
    templates/
      base.html       # Layout: nav, lang switcher, footer
      index.html      # Hero + newsletter CTA + post list
      post.html       # Article detail + TOC + related + progress bar
      tags.html       # Tag cloud
      search.html     # Search posts by title
      archive.html    # Monthly archive
      about.html      # Profile page
      404.html        # 404 page
      admin/          # login, dashboard, edit, profile
    i18n/
      zh-hans.json    # 116 simplified Chinese UI strings
      zh-hant.json    # 116 traditional Chinese UI strings
      en.json         # 116 English UI strings
      fr.json         # 116 French UI strings
  static/
    css/style.css     # Clean white/amber Ali Abdaal-inspired design
    logo.svg          # Brand logo (amber accent)
    favicon.svg       # Tab icon
    uploads/          # Image uploads from admin editor
  run.py              # uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
  start.bat           # Windows double-click launcher
  requirements.txt    # Dependencies
```

## Routes & Language Support
- All routes work at `/` (default zh-hans lang) and with prefixes: `/zh-hans/`, `/zh-hant/`, `/en/`, `/fr/`
- Language set via URL prefix → `request.state.lang` → `_()` function in templates
- `/admin/*` routes always at `/admin/...` (language from cookie/fallback)
- RSS at `/feed.xml`

## Models
- **Post**: id, title, slug(unique), content(MD), tags(CSV), published(bool), views(int), created_at, updated_at
- **Profile**: id=1, name, title, bio(MD), avatar, skills(CSV), company, location, email, github, linkedin, twitter, website

## Design Conventions (Ali Abdaal Inspired)
- **Colors**: `#ffffff` bg, `#1a1a1a` text, `#f59e0b` amber accent, `#f7f7f7` muted bg, `#7a7a7a` muted text
- **Layout**: Max-width 720px content, 960px nav/footer. Lots of whitespace. Minimal borders.
- **Hero**: Greeting + name + intro + optional avatar. Laid-back personal tone.
- **Cards**: Border-bottom list style (no boxes/shadows on homepage).
- **Newsletter**: Grey card with email input + subscribe button.
- **Typography**: Inter font, clean sans-serif hierarchy.
- **Nav**: Sticky top bar with left logo + right links + language switcher.

## i18n Pattern
- All UI strings in JSON files: `app/i18n/{lang}.json`
- Templates use `{{ _("key") }}` — the `_()` function auto-selects current lang
- Variable interpolation: `{{ _("key", count=val, q="text") }}`
- Add a new language: create `app/i18n/{code}.json` with all 116 keys, add code to `SUPPORTED_LANGS` in `i18n.py`
- Profile bio and post content are NOT translated (authored directly by user)

## Development Workflow
- **New post**: Via admin UI at `/admin/post/new` (or API, not exposed)
- **Style changes**: Edit `static/css/style.css` — pure CSS, no preprocessor
- **Add translation key**: Add to all 4 JSON files + use `{{ _("key") }}` in template
- **Deploy**: `pip install -r requirements.txt && python run.py`

## Content Guidelines
- Personal/lifestyle writing (travel, reading, photography, food, daily life)
- Markdown format, Chinese content
- Avoid heavy AI/ML topics (profile is "独立创作者 / 生活记录者")
- Posts use H2/H3 for headings (auto-extracted for TOC sidebar)
