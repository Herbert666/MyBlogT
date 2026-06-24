import json, os, re
from functools import partial

_I18N_DIR = os.path.dirname(os.path.abspath(__file__))
_TRANSLATIONS = {}

def load_translations():
    for lang in ("zh-hans", "zh-hant", "en", "fr"):
        path = os.path.join(_I18N_DIR, "i18n", f"{lang}.json")
        with open(path, "r", encoding="utf-8") as f:
            _TRANSLATIONS[lang] = json.load(f)

load_translations()

SUPPORTED_LANGS = list(_TRANSLATIONS.keys())
DEFAULT_LANG = "zh-hans"

def t(key: str, lang: str = DEFAULT_LANG, **kwargs) -> str:
    texts = _TRANSLATIONS.get(lang, _TRANSLATIONS[DEFAULT_LANG])
    val = texts.get(key, key)
    if kwargs:
        for k, v in kwargs.items():
            val = val.replace("{{" + k + "}}", str(v))
    return val

def lang_from_path(path: str) -> str:
    m = re.match(r"^/(zh-hans|zh-hant|en|fr)(/|$)", path)
    if m:
        return m.group(1)
    return DEFAULT_LANG

def strip_lang(path: str) -> str:
    return re.sub(r"^/(zh-hans|zh-hant|en|fr)", "", path) or "/"

def url_for_lang(path: str, target_lang: str) -> str:
    base = strip_lang(path)
    if target_lang == DEFAULT_LANG:
        return base or "/"
    return f"/{target_lang}{base or '/'}"
