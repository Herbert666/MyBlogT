from fastapi.templating import Jinja2Templates
from app.i18n import t as _t, DEFAULT_LANG, SUPPORTED_LANGS, url_for_lang

templates = Jinja2Templates(directory="app/templates")


def _make_lang_ctx(lang: str):
    langs_info = []
    for l in SUPPORTED_LANGS:
        label = _t(f"lang_{l}", l)
        active = l == lang
        langs_info.append({"code": l, "label": label, "active": active})
    return {
        "_": lambda key, **kw: _t(key, lang, **kw),
        "t": lambda key, **kw: _t(key, lang, **kw),
        "lang": lang,
        "langs": langs_info,
        "lang_prefix": "" if lang == DEFAULT_LANG else f"/{lang}",
        "is_default_lang": lang == DEFAULT_LANG,
    }


def render(name: str, request, **kwargs):
    lang = getattr(request.state, "lang", DEFAULT_LANG)
    ctx = _make_lang_ctx(lang)
    ctx.update(kwargs)
    ctx["request"] = request
    return templates.TemplateResponse(name, ctx)
