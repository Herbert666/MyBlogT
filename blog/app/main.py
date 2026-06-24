import re
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from app.database import init_db
from app.routes.blog import router as blog_router
from app.routes.admin import router as admin_router
from app.i18n import SUPPORTED_LANGS, DEFAULT_LANG

LANG_PREFIX = re.compile(r"^/(" + "|".join(SUPPORTED_LANGS) + r")(/|$)")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Mingyuan's Nook", lifespan=lifespan)


@app.middleware("http")
async def lang_middleware(request: Request, call_next):
    path = request.url.path
    m = LANG_PREFIX.match(path)
    if m:
        lang = m.group(1)
        new_path = path[m.end() - 1:]  # keep trailing slash or start
        if not new_path:
            new_path = "/"
        request.scope["path"] = new_path
        request.state.lang = lang
    else:
        request.state.lang = DEFAULT_LANG
    response: Response = await call_next(request)
    return response


app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(blog_router)
app.include_router(admin_router)
