#!/usr/bin/env python3
"""Static site generator for the Yeremchuk Dental website.

    python3 build.py            -> builds ./docs (GitHub Pages ready, relative links)

Content lives in src/content/*.json (extracted from the original site by tools/extract.py,
plus hand-edited categories.json). Assets live in src/assets.
"""
import html
import json
import os
import re
import shutil
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "docs")
C = os.path.join(SRC, "content")
DOMAIN = "https://yeremchukdental.ua"
YEAR = date.today().year


def load(name):
    return json.load(open(os.path.join(C, name + ".json"), encoding="utf-8"))


PRICES_IF = load("prices_if")
PRICES_CV = load("prices_cv")
TREE = load("services_if")
TREE_CV = load("services_cv")
SVC = load("service_pages")
CATS = load("categories")
STAFF = load("staff")
REVIEWS = load("reviews")
FAQ = load("faq")
PORTFOLIO = load("portfolio")
GALLERY = load("gallery")
POSTS = [p for p in load("posts") if len(re.sub("<[^>]+>", "", p["html"]).strip()) > 50]  # drop empty/technical posts
PAGES = load("pages")
IMG_SIZES = load("image_sizes")

# --------------------------------------------------------------------------- facts
PHONE = "+38 (099) 001-61-06"
PHONE_TEL = "+380990016106"
EMAIL = "royal.med.if@gmail.com"
HOURS = "Пн–Сб 8:00–20:00"
RATING, RATING_N = "4.98", 49
SOCIAL = {
    "instagram": "https://www.instagram.com/yeremchuk_dental_if/",
    "facebook": "https://www.facebook.com/royal.dental.if/",
    "viber": "viber://chat?number=%2B380990016106",
    "telegram": "https://t.me/+380990016106",
    "whatsapp": "https://api.whatsapp.com/send/?phone=380938466674",
}
CLINICS = [
    {"key": "if", "city": "Івано-Франківськ", "addr": "вул. Військова, 1", "street": "вул. Військова, 1",
     "map": "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d2622.144695930326!2d24.709394!3d48.9126354!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x4730c188c1c2af0d%3A0xe68b44fc5ca322b7!2sYeremchuk%20Dental!5e0!3m2!1suk!2sua!4v1766576028774!5m2!1suk!2sua",
     "route": "https://www.google.com/maps/search/?api=1&query=Yeremchuk+Dental+%D0%92%D1%96%D0%B9%D1%81%D1%8C%D0%BA%D0%BE%D0%B2%D0%B0+1+%D0%86%D0%B2%D0%B0%D0%BD%D0%BE-%D0%A4%D1%80%D0%B0%D0%BD%D0%BA%D1%96%D0%B2%D1%81%D1%8C%D0%BA",
     "geo": (48.9126354, 24.709394), "contacts": "/contacts/", "prices": "/price-list/"},
    {"key": "cv", "city": "Чернівці", "addr": "вул. Руська, 237", "street": "вул. Руська, 237",
     "map": "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d2655.2777442690412!2d25.98211457761531!3d48.278272271259354!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x473409c62da2273b%3A0x67e7b26090421703!2sYeremchuk%20Dental!5e0!3m2!1suk!2sua!4v1766575879722!5m2!1suk!2sua",
     "route": "https://www.google.com/maps/search/?api=1&query=Yeremchuk+Dental+%D0%A0%D1%83%D1%81%D1%8C%D0%BA%D0%B0+237+%D0%A7%D0%B5%D1%80%D0%BD%D1%96%D0%B2%D1%86%D1%96",
     "geo": (48.2782722, 25.9821145), "contacts": "/chernivtsi/kontakty-chernivczi/", "prices": "/price-list-chernivtsi/"},
]

E = html.escape


def esc(s):
    return E(s or "", quote=True)


# --------------------------------------------------------------------------- icons
ICONS = {
    "phone": '<path d="M5 4h3.2l1.6 4-2 1.3a11 11 0 0 0 6.9 6.9l1.3-2 4 1.6V19a2 2 0 0 1-2 2A17 17 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-l": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "arrow-ur": '<path d="M7 17 17 7M8 7h9v9"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "check": '<path d="m5 12.5 4.2 4.2L19 7"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "shield": '<path d="M12 3 5 6v5.5c0 4.4 3 8.2 7 9.5 4-1.3 7-5.1 7-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "sparkle": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 13.8-1.5 7 5-2.6 5 2.6-1.5-7"/><path d="m10 9 1.4 1.4L14.2 7.6"/>',
    "wallet": '<path d="M4 7.5A2.5 2.5 0 0 1 6.5 5H18v3"/><rect x="4" y="8" width="16.5" height="11.5" rx="2.5"/><path d="M16 13.8h1.5"/>',
    "scan": '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><path d="M9 9.5c0-1.4 1.1-2.2 2-2.2.5 0 .8.3 1 .3s.5-.3 1-.3c.9 0 2 .8 2 2.2 0 1.3-.7 2.3-.9 3.5-.2.9-.3 2.5-.8 2.5-.6 0-.6-2-1.3-2s-.7 2-1.3 2c-.5 0-.6-1.6-.8-2.5-.2-1.2-.9-2.2-.9-3.5z"/>',
    "doc": '<path d="M7 3.5h7l4 4V19a1.5 1.5 0 0 1-1.5 1.5h-9.5A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5z"/><path d="M14 3.5V8h4M9 12.5h6M9 16h6"/>',
    "users": '<circle cx="9" cy="8.5" r="3.5"/><path d="M2.5 20c.6-3.6 3.3-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><path d="M16 5.2a3.4 3.4 0 0 1 0 6.6M18 14.8c2 .7 3.2 2.5 3.5 5.2"/>',
    "chat": '<path d="M4 5.5h16v10.5H9.5L5 19.5V16H4z"/><path d="M8 10.5h.01M12 10.5h.01M16 10.5h.01"/>',
    "video": '<rect x="3" y="6" width="13" height="12" rx="2.5"/><path d="m16 10.5 5-3v9l-5-3"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.8 5.5 3.8 9S14.6 18.5 12 21c-2.6-2.5-3.8-5.5-3.8-9S9.4 5.5 12 3z"/>',
    "brief": '<rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7M3 12.5h18"/>',
    "heart": '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
    "percent": '<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.8h.01"/>',
    "image": '<rect x="3" y="4.5" width="18" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="m21 16-5-5-9 8.5"/>',
    "drag": '<path d="m9 7-5 5 5 5M15 7l5 5-5 5"/>',
    "star": '<path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.9z"/>',
    # dental set
    "tooth": '<path d="M8 3.8c-2.4 0-4.2 1.9-4.2 4.6 0 2.2.9 3.7 1.6 5.6.8 2 .9 4.6 1.6 6.4.4 1 1.6 1 2 0 .6-1.6.9-4.4 2-5.1a1.9 1.9 0 0 1 2 0c1.1.7 1.4 3.5 2 5.1.4 1 1.6 1 2 0 .7-1.8.8-4.4 1.6-6.4.7-1.9 1.6-3.4 1.6-5.6 0-2.7-1.8-4.6-4.2-4.6-1.8 0-2.6 1-4 1s-2.2-1-4-1z"/>',
    "implant": '<path d="M7.2 3h9.6c1.5 0 2.5 1.3 2.2 2.7l-.5 2.4c-.2 1-1.1 1.8-2.1 1.8H7.6c-1 0-1.9-.8-2.1-1.8L5 5.7C4.7 4.3 5.7 3 7.2 3z"/><path d="M10 10v2.2h4V10M8.6 12.2h6.8M9 15h6M9.4 17.8h5.2M10.2 20.6h3.6M8.6 12.2l1.6 8.4M15.4 12.2l-1.6 8.4"/>',
    "braces": '<path d="M3 8.5c3 3.3 15 3.3 18 0M3.5 15.5c3-2.2 14-2.2 17 0"/><rect x="5" y="9" width="3" height="3" rx=".6"/><rect x="10.5" y="10" width="3" height="3" rx=".6"/><rect x="16" y="9" width="3" height="3" rx=".6"/><path d="M3 10.5h18"/>',
    "crown": '<path d="m4 8 3.6 3.2L12 5l4.4 6.2L20 8l-1.6 9.5H5.6z"/><path d="M6 20.5h12"/>',
    "veneer": '<path d="M8 3.8c-2.4 0-4.2 1.9-4.2 4.6 0 2.2.9 3.7 1.6 5.6.8 2 .9 4.6 1.6 6.4.4 1 1.6 1 2 0 .6-1.6.9-4.4 2-5.1a1.9 1.9 0 0 1 2 0c1.1.7 1.4 3.5 2 5.1.4 1 1.6 1 2 0 .7-1.8.8-4.4 1.6-6.4.7-1.9 1.6-3.4 1.6-5.6 0-2.7-1.8-4.6-4.2-4.6-1.8 0-2.6 1-4 1s-2.2-1-4-1z"/><path d="M6.5 7.5c1.6-1.6 3.4-1 5.5-1s3.9-.6 5.5 1"/>',
    "canal": '<path d="M8 3.8c-2.4 0-4.2 1.9-4.2 4.6 0 2.2.9 3.7 1.6 5.6.8 2 .9 4.6 1.6 6.4.4 1 1.6 1 2 0 .6-1.6.9-4.4 2-5.1a1.9 1.9 0 0 1 2 0c1.1.7 1.4 3.5 2 5.1.4 1 1.6 1 2 0 .7-1.8.8-4.4 1.6-6.4.7-1.9 1.6-3.4 1.6-5.6 0-2.7-1.8-4.6-4.2-4.6-1.8 0-2.6 1-4 1s-2.2-1-4-1z"/><path d="M9.6 9.5c-.3 3 .1 6 .7 9M14.4 9.5c.3 3-.1 6-.7 9M9.6 9.5h4.8"/>',
    "extraction": '<path d="M8.3 9.5c-2 0-3.5 1.6-3.5 3.8 0 1.8.7 3 1.3 4.6.6 1.6.7 2.8 1.3 3.5.4.4 1 .3 1.3-.3.5-1.3.6-2.6 1.5-3.2a1.6 1.6 0 0 1 1.6 0c.9.6 1 1.9 1.5 3.2.3.6.9.7 1.3.3.6-.7.7-1.9 1.3-3.5.6-1.6 1.3-2.8 1.3-4.6 0-2.2-1.5-3.8-3.5-3.8-1.5 0-2.1.8-3.3.8s-1.8-.8-3.3-.8z"/><path d="M12 7V2.5M9.5 5 12 2.5 14.5 5"/>',
    "kids": '<circle cx="12" cy="12" r="9"/><path d="M8.3 14.2c1.9 2.3 5.5 2.3 7.4 0M9 9.8h.01M15 9.8h.01"/>',
    "hygiene": '<path d="M4 20 14.5 9.5M13 8l3 3 4-4-3-3z"/><path d="M15.5 4.5l.5-1.5M18.5 7.5 20 7M17.5 5.5l1.5-1.5"/>',
    "whitening": '<path d="M7.5 6.3c-2 0-3.5 1.6-3.5 3.9 0 1.8.7 3.1 1.3 4.7.7 1.7.8 3.9 1.4 5.4.3.8 1.3.8 1.7 0 .5-1.4.8-3.7 1.7-4.3a1.6 1.6 0 0 1 1.7 0c.9.6 1.2 2.9 1.7 4.3.4.8 1.4.8 1.7 0 .6-1.5.7-3.7 1.4-5.4.6-1.6 1.3-2.9 1.3-4.7"/><path d="M18.5 2.5v4M16.5 4.5h4M13 3.5v2M12 4.5h2"/>',
    "gum": '<path d="M3 13c2.5-2.2 4-2.2 6 0s4 2.2 6 0 3.5-2.2 6 0"/><path d="M6.5 12.2V8.5c0-2.4 1.3-4 3-4 .9 0 1.6.5 2.5.5s1.6-.5 2.5-.5c1.7 0 3 1.6 3 4v3.7"/><path d="M5 17.5h14"/>',
    "smile": '<path d="M3 9.5c4.5 7 13.5 7 18 0"/><path d="M6 11.5v2M9.5 13v2.3M14.5 13v2.3M18 11.5v2"/>',
    "surgery": '<path d="m20 4-11 11-3 1 1-3L18 2z"/><path d="M4.5 19.5c2.5 1.5 6 1 8-1"/>',
    "kid": '<circle cx="12" cy="12" r="9"/><path d="M8.3 14.2c1.9 2.3 5.5 2.3 7.4 0M9 9.8h.01M15 9.8h.01"/>',
    # brands (filled)
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="3.8"/><path d="M17.2 6.8h.01"/>',
    "facebook": '<path d="M14.5 21v-7.5h2.8l.4-3.2h-3.2V8.4c0-.9.3-1.6 1.6-1.6h1.7V4a22 22 0 0 0-2.5-.1c-2.5 0-4.1 1.5-4.1 4.2v2.3H8.3v3.2h2.9V21"/>',
    "viber": '<path d="M12 3c4.8 0 8 2.3 8 7.3 0 4.7-3 7.4-8 7.4l-.9-.1L7 20.5v-3.7C4.6 15.5 4 13.3 4 10.3 4 5.3 7.2 3 12 3z"/><path d="M9.2 7.6c.3-.2.8-.2 1 .2l.7 1.2c.2.4.1.8-.2 1l-.4.3c.4 1.2 1.3 2.1 2.5 2.6l.3-.4c.3-.3.7-.4 1-.2l1.2.7c.4.2.4.7.2 1-.6.9-1.4 1.2-2.4.8a7.5 7.5 0 0 1-4.6-4.6c-.4-1 0-1.9.7-2.6zM13 6.6a3.4 3.4 0 0 1 3.1 3.2"/>',
    "telegram": '<path d="m21 4-3 16-5.5-4.6L9.5 18l.4-4.6L18 6.5 7.6 12.6 3 11z"/>',
    "whatsapp": '<path d="M4 20.5l1.2-4.2A8.5 8.5 0 1 1 8 19.2z"/><path d="M9.2 8.3c.2-.4.5-.5.9-.5h.4c.2 0 .4.1.5.4l.7 1.6c.1.2 0 .5-.1.7l-.5.6c.5 1.1 1.4 2 2.6 2.6l.6-.6c.2-.2.5-.2.7-.1l1.6.7c.2.1.4.3.3.6v.3c0 .5-.2.8-.6 1.1-1.5.9-3.6 0-5.2-1.6S8.4 9.9 9.2 8.3z"/>',
}


def ico(name, cls="ico", label=None):
    a = f' role="img" aria-label="{esc(label)}"' if label else ' aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 24 24"{a}><use href="#i-{name}"/></svg>'


def sprite():
    syms = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
    star = '<symbol id="i-starf" viewBox="0 0 24 24"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.9z"/></symbol>'
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{syms}{star}</svg>'


def stars(n=5):
    return '<span class="stars" aria-hidden="true">' + "".join('<svg viewBox="0 0 24 24"><use href="#i-starf"/></svg>' for _ in range(n)) + "</span>"


LOTUS = '<img class="{cls}" src="/assets/brand/mark.svg" alt="" aria-hidden="true" width="923" height="923" loading="lazy">'


def lotus(cls):
    return LOTUS.format(cls=cls)


# --------------------------------------------------------------------------- data helpers

def all_price_items(prices):
    for c in prices:
        for it in c["items"]:
            yield c["cat"], it


def price_of(cat, item, prices=PRICES_IF):
    for c in prices:
        if c["cat"] == cat:
            for it in c["items"]:
                if it["name"].startswith(item) or it["name"] == item:
                    return it
    return None


def price_text(p):
    """'від 21 600 грн' -> ('від', '21 600 грн')"""
    v = p["price"].strip()
    if v.startswith("від"):
        return "від " + v[3:].strip()
    return v


def from_price(cat_slug):
    c = CATS.get(cat_slug)
    if not c or not c.get("price_from"):
        return None
    it = price_of(c["price_from"]["cat"], c["price_from"]["item"])
    if not it:
        return None
    v = it["price"].strip()
    return v if v.startswith("від") else "від " + v


def img(src, alt="", cls="", sizes=None, lazy=True, w=None, h=None, extra=""):
    key = src.replace("/assets/img/", "")
    if (w is None or h is None) and key in IMG_SIZES:
        w, h = IMG_SIZES[key]
    wh = f' width="{w}" height="{h}"' if w and h else ""
    c = f' class="{cls}"' if cls else ""
    ld = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img src="{src}" alt="{esc(alt)}"{c}{wh}{ld}{extra}>'


STAFF_BY = {s["slug"]: s for s in STAFF}
CAT_ORDER = ["implantacziya-zubiv", "virivnyuvannya-prikusu", "protezuvannya-zubiv", "viniri-estetichne-protezuvannya",
             "likuvannya-restavracziya-zubiv", "likuvannya-kanaliv", "vidalennya-zubiv", "dityacha-stomatologiya",
             "profesijna-gigiyena-porozhnini-rota", "vidbilyuvannya-zubiv", "likuvannya-yasen", "estetichna-stomatologiya",
             "hirurgichne-likuvannya", "profilaktychna-stomatologiya"]

# tree lookup: category path -> children; plus category name from tree
TREE_BY = {c["path"]: c for c in TREE["categories"]}
# add category for 'profilaktychna' (absent from tree categories maybe)
SERVICE_OPTIONS = ["Консультація", "Імплантація зубів", "Вирівнювання прикусу (брекети, елайнери)", "Протезування / коронки",
                   "Вініри", "Лікування зубів", "Лікування каналів", "Видалення зубів", "Дитяча стоматологія",
                   "Професійна гігієна", "Відбілювання", "Лікування ясен", "Інше"]
CAT_TO_OPTION = {"implantacziya-zubiv": "Імплантація зубів", "virivnyuvannya-prikusu": "Вирівнювання прикусу (брекети, елайнери)",
                 "protezuvannya-zubiv": "Протезування / коронки", "viniri-estetichne-protezuvannya": "Вініри",
                 "likuvannya-restavracziya-zubiv": "Лікування зубів", "likuvannya-kanaliv": "Лікування каналів",
                 "vidalennya-zubiv": "Видалення зубів", "dityacha-stomatologiya": "Дитяча стоматологія",
                 "profesijna-gigiyena-porozhnini-rota": "Професійна гігієна", "vidbilyuvannya-zubiv": "Відбілювання",
                 "likuvannya-yasen": "Лікування ясен", "estetichna-stomatologiya": "Вініри",
                 "hirurgichne-likuvannya": "Видалення зубів", "profilaktychna-stomatologiya": "Професійна гігієна"}


def clean_title(t):
    t = re.sub(r"^ᐉ\s*", "", t or "")
    return t.strip()


def fix_html(h):
    h = h.replace("[email&#160;protected]", EMAIL).replace("[email protected]", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    h = re.sub(r"Тичини,?\s*61", "Військова, 1", h)
    h = h.replace("Роял Дентал", "Yeremchuk Dental").replace("Royal Dental", "Yeremchuk Dental")
    h = h.replace("<ul></ul>", "")
    return h


# --------------------------------------------------------------------------- page chrome

NAV_INFO = [("/pro-nas/", "Про клініку"), ("/galereya/", "Галерея"), ("/novini/", "Статті та новини"),
            ("/faq/", "Питання та відповіді"), ("/chapu/", "Відеовідповіді лікарів"), ("/online/", "Онлайн-консультація"),
            ("/stomatologichniy-turyzm/", "Стоматологічний туризм"), ("/vakansiyi/", "Вакансії")]


def mega_menu():
    items = []
    for slug in CAT_ORDER[:12]:
        c = CATS[slug]
        p = f"/service/{slug}/"
        fp = from_price(slug)
        items.append(f'<a class="mega__item" href="{p}">{ico(c["icon"])}<div><b>{esc(c["short"])}</b><span>{esc(fp) if fp else esc(c["card"][:48])}</span></div></a>')
    return (f'<div class="drop mega" role="menu"><div class="mega__grid">{"".join(items)}</div>'
            f'<div class="mega__foot"><p>Не знаєте, що обрати? Почніть з консультації — лікар складе план і кошторис.</p>'
            f'<div class="flex"><a class="btn btn--ghost btn--sm" href="/services/">Усі послуги</a>'
            f'<button class="btn btn--sm" data-modal="m-book" data-source="mega-menu">Записатися</button></div></div></div>')


def header(cur):
    def nl(href, label, extra=""):
        cc = ' aria-current="page"' if cur == href else ""
        return f'<a class="nav__link" href="{href}"{cc}{extra}>{label}</a>'
    info = "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in NAV_INFO)
    cities = "".join(f'<a href="{h}">{t}</a>' for h, t in [("/contacts/", "Івано-Франківськ"), ("/chernivtsi/", "Чернівці")])
    topbar = f'''<div class="topbar"><div class="wrap">
<ul class="topbar__list">
<li><a class="topbar__item" href="/contacts/">{ico("pin")}Івано-Франківськ, вул. Військова, 1</a></li>
<li><a class="topbar__item" href="/chernivtsi/kontakty-chernivczi/">{ico("pin")}Чернівці, вул. Руська, 237</a></li>
<li class="topbar__item">{ico("clock")}{HOURS}</li></ul>
<ul class="topbar__list"><li><a class="topbar__item topbar__phone" href="tel:{PHONE_TEL}" data-loc="topbar">{ico("phone")}{PHONE}</a></li><li><a class="topbar__item" href="/online/">{ico("video")}Онлайн-консультація</a></li>
<li class="topbar__social">
<a href="{SOCIAL["instagram"]}" target="_blank" rel="noopener" aria-label="Instagram">{ico("instagram")}</a>
<a href="{SOCIAL["facebook"]}" target="_blank" rel="noopener" aria-label="Facebook">{ico("facebook")}</a>
<a href="{SOCIAL["viber"]}" aria-label="Viber">{ico("viber")}</a>
<a href="{SOCIAL["telegram"]}" target="_blank" rel="noopener" aria-label="Telegram">{ico("telegram")}</a></li></ul>
</div></div>'''
    nav = f'''<nav class="nav" aria-label="Головне меню"><ul class="nav__list">
<li class="nav__item">{nl("/services/", "Послуги " + ico("chev", "ico chev"), ' aria-haspopup="true"')}{mega_menu()}</li>
<li class="nav__item">{nl("/price-list/", "Ціни")}</li>
<li class="nav__item">{nl("/staff/", "Лікарі")}</li>
<li class="nav__item">{nl("/portfolio/", "Наші роботи")}</li>
<li class="nav__item">{nl("/reviews/", "Відгуки")}</li>
<li class="nav__item">{nl("/specials/", "Акції")}</li>
<li class="nav__item">{nl("/pro-nas/", "Клініка " + ico("chev", "ico chev"), ' aria-haspopup="true"')}<div class="drop">{info}</div></li>
<li class="nav__item">{nl("/contacts/", "Контакти " + ico("chev", "ico chev"), ' aria-haspopup="true"')}<div class="drop">{cities}</div></li>
</ul></nav>'''
    return f'''{topbar}<header class="header"><div class="wrap header__in">
<a class="logo" href="/" aria-label="Yeremchuk Dental — на головну"><img src="/assets/brand/logo-h.svg" alt="Yeremchuk Dental" width="2736" height="361"></a>
{nav}
<div class="header__cta"><a class="header__phone" href="tel:{PHONE_TEL}" data-loc="header"><small>{HOURS}</small>{PHONE}</a>
<button class="btn btn--sm" data-modal="m-book" data-source="header">Записатися</button></div>
<a class="header__call-m" href="tel:{PHONE_TEL}" aria-label="Подзвонити" data-loc="header-m">{ico("phone")}</a>
<button class="burger" data-drawer-open aria-controls="drawer" aria-expanded="false" aria-label="Відкрити меню"><span></span></button>
</div></header>'''


def drawer():
    svc = "".join(f'<li><a href="/service/{s}/">{esc(CATS[s]["short"])}</a></li>' for s in CAT_ORDER)
    info = "".join(f'<li><a href="{h}">{esc(t)}</a></li>' for h, t in NAV_INFO)
    return f'''<div class="drawer" id="drawer" aria-hidden="true"><div class="drawer__bg" data-drawer-close></div>
<div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Меню">
<div class="drawer__head"><img src="/assets/brand/logo-h.svg" alt="Yeremchuk Dental" width="2736" height="361"><button class="close" data-drawer-close aria-label="Закрити меню">{ico("close")}</button></div>
<div class="drawer__body"><ul>
<li><details><summary>Послуги {ico("chev", "ico chev")}</summary><ul class="drawer__sub">{svc}<li><a href="/services/"><b>Усі послуги →</b></a></li></ul></details></li>
<li><a href="/price-list/">Ціни</a></li><li><a href="/staff/">Лікарі</a></li><li><a href="/portfolio/">Наші роботи</a></li>
<li><a href="/reviews/">Відгуки</a></li><li><a href="/specials/">Акції</a></li>
<li><details><summary>Про клініку {ico("chev", "ico chev")}</summary><ul class="drawer__sub">{info}</ul></details></li>
<li><a href="/contacts/">Контакти · Івано-Франківськ</a></li><li><a href="/chernivtsi/">Клініка в Чернівцях</a></li>
</ul></div>
<div class="drawer__foot"><a class="btn btn--navy btn--block" href="tel:{PHONE_TEL}" data-loc="drawer">{ico("phone")}{PHONE}</a>
<button class="btn btn--block" data-modal="m-book" data-source="drawer">Записатися на прийом</button></div>
</div></div>'''


def footer():
    svc = "".join(f'<li><a href="/service/{s}/">{esc(CATS[s]["short"])}</a></li>' for s in CAT_ORDER[:9])
    return f'''<footer class="footer">{lotus("footer__lotus")}<div class="wrap">
<div class="footer__top">
<div class="footer__brand"><img src="/assets/brand/logo-h-tag-light.svg" alt="Yeremchuk Dental — безболісно, якісно, стерильно" width="2736" height="361" loading="lazy">
<p>Простір сучасної стоматології та імплантації. Працюємо з 2019 року в Івано-Франківську та з 2023 року — в Чернівцях.</p>
<a class="footer__rating" href="/reviews/">{stars()}<span><b>{RATING}/5</b> · {RATING_N} відгуків</span></a></div>
<div><h2>Послуги</h2><ul>{svc}<li><a href="/services/">Усі послуги</a></li></ul></div>
<div><h2>Пацієнтам</h2><ul><li><a href="/price-list/">Ціни</a></li><li><a href="/specials/">Акції</a></li><li><a href="/staff/">Лікарі</a></li><li><a href="/portfolio/">Наші роботи</a></li><li><a href="/reviews/">Відгуки</a></li><li><a href="/faq/">Питання та відповіді</a></li><li><a href="/novini/">Статті</a></li><li><a href="/pro-nas/">Про клініку</a></li><li><a href="/vakansiyi/">Вакансії</a></li></ul></div>
<div><h2>Контакти</h2>
<a class="footer__phone" href="tel:{PHONE_TEL}" data-loc="footer">{PHONE}</a><p class="mt-s">{HOURS}</p>
<ul class="mt-s"><li><a href="/contacts/">Івано-Франківськ, вул. Військова, 1</a></li><li><a href="/chernivtsi/kontakty-chernivczi/">Чернівці, вул. Руська, 237</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul>
<div class="footer__social">
<a href="{SOCIAL["instagram"]}" target="_blank" rel="noopener" aria-label="Instagram">{ico("instagram")}</a>
<a href="{SOCIAL["facebook"]}" target="_blank" rel="noopener" aria-label="Facebook">{ico("facebook")}</a>
<a href="{SOCIAL["viber"]}" aria-label="Viber">{ico("viber")}</a>
<a href="{SOCIAL["telegram"]}" target="_blank" rel="noopener" aria-label="Telegram">{ico("telegram")}</a>
<a href="{SOCIAL["whatsapp"]}" target="_blank" rel="noopener" aria-label="WhatsApp">{ico("whatsapp")}</a></div></div>
</div>
<div class="footer__bottom"><span>© 2019–{YEAR} Yeremchuk Dental. Професійні послуги стоматології.</span><a href="/privacy-policy/">Політика конфіденційності</a></div>
</div></footer>'''


def service_select(selected=""):
    opts = "".join(f'<option{" selected" if o == selected else ""}>{esc(o)}</option>' for o in SERVICE_OPTIONS)
    return f'<select class="select" name="service" id="{{id}}-svc"><option value="">Оберіть послугу</option>{opts}</select>'


def lead_form(fid, button="Записатися на прийом", with_service=True, with_city=True, selected="", comment=False,
              kind="booking", comment_label="Коментар", comment_required=False, phone_label="Телефон"):
    city = ""
    if with_city:
        city = f'''<div class="field"><span class="sr-only">Місто</span><div class="seg" role="radiogroup" aria-label="Оберіть клініку">
<label><input type="radio" name="city" value="Івано-Франківськ" checked><span>Івано-Франківськ</span></label>
<label><input type="radio" name="city" value="Чернівці"><span>Чернівці</span></label></div></div>'''
    svc = ""
    if with_service:
        svc = f'<div class="field"><label for="{fid}-svc">Послуга</label>{service_select(selected).replace("{id}", fid)}</div>'
    cm = ""
    if comment:
        req = " required" if comment_required else ""
        cm = f'<div class="field"><label for="{fid}-c">{esc(comment_label)}</label><textarea class="textarea" id="{fid}-c" name="comment"{req}></textarea><span class="field__err">Будь ласка, заповніть це поле</span></div>'
    return f'''<div data-form-wrap><form class="form" data-lead="{kind}" action="#" method="post">
{city}
<div class="form__row"><div class="field"><label for="{fid}-n">Ваше ім’я</label><input class="input" id="{fid}-n" name="name" autocomplete="name" required placeholder="Ім’я"><span class="field__err">Вкажіть, будь ласка, ім’я</span></div>
<div class="field"><label for="{fid}-p">{esc(phone_label)}</label><input class="input" id="{fid}-p" name="phone" type="tel" inputmode="tel" autocomplete="tel" required placeholder="+38 (0__) ___-__-__"><span class="field__err">Вкажіть номер у форматі +38 (0XX) XXX-XX-XX</span></div></div>
{svc}{cm}
<input type="text" name="website" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">
<input type="hidden" name="source" value="">
<label class="check"><input type="checkbox" name="consent" required checked><span>Погоджуюсь з <a href="/privacy-policy/" target="_blank">обробкою персональних даних</a></span></label>
<button class="btn btn--lg btn--block" type="submit">{esc(button)}</button>
<p class="form__error small" hidden style="color:var(--err)">Не вдалося надіслати заявку. Будь ласка, зателефонуйте нам: <a href="tel:{PHONE_TEL}">{PHONE}</a></p>
<p class="form__note">{ico("shield")}Передзвонимо протягом робочого дня й узгодимо зручний час</p>
</form>
<div class="form-success" role="status"><div class="ok-ic">{ico("check")}</div><h3 class="h3">Дякуємо! Заявку отримано</h3>
<p class="muted">Адміністратор зателефонує вам найближчим часом, щоб узгодити час візиту. Якщо питання термінове — телефонуйте: <a href="tel:{PHONE_TEL}"><b>{PHONE}</b></a></p></div></div>'''


def modals():
    return f'''<div class="modal" id="m-book" aria-hidden="true"><div class="modal__bg" data-modal-close></div>
<div class="modal__box" role="dialog" aria-modal="true" aria-labelledby="m-book-t"><button class="close" data-modal-close aria-label="Закрити">{ico("close")}</button>
<h2 id="m-book-t" data-modal-title>Запис на прийом</h2><p class="modal__lead">Залиште контакти — адміністратор зателефонує та узгодить зручний час.</p>
{lead_form("mb")}</div></div>
<div class="modal" id="m-call" aria-hidden="true"><div class="modal__bg" data-modal-close></div>
<div class="modal__box" role="dialog" aria-modal="true" aria-labelledby="m-call-t"><button class="close" data-modal-close aria-label="Закрити">{ico("close")}</button>
<h2 id="m-call-t">Зворотний дзвінок</h2><p class="modal__lead">Передзвонимо та відповімо на всі запитання.</p>
{lead_form("mc", button="Передзвоніть мені", with_service=False, kind="callback")}</div></div>
<div class="modal modal--img" id="m-img" aria-hidden="true"><div class="modal__bg" data-modal-close></div>
<div class="modal__box" role="dialog" aria-modal="true" aria-label="Перегляд зображення"><button class="close" data-modal-close aria-label="Закрити">{ico("close")}</button><img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" alt=""></div></div>'''


def mbar():
    return f'''<div class="mbar" aria-label="Швидкий зв’язок">
<a class="mbar__ic" href="tel:{PHONE_TEL}" aria-label="Подзвонити" data-loc="mbar">{ico("phone")}</a>
<a class="mbar__ic" href="{SOCIAL["viber"]}" aria-label="Написати у Viber" data-loc="mbar">{ico("viber")}</a>
<a class="mbar__ic" href="{SOCIAL["telegram"]}" target="_blank" rel="noopener" aria-label="Написати у Telegram" data-loc="mbar">{ico("telegram")}</a>
<button class="btn" data-modal="m-book" data-source="mobile-bar">Записатися</button></div>'''


def clinic_schema():
    locs = []
    for c in CLINICS:
        locs.append({
            "@type": "Dentist", "name": f"Yeremchuk Dental — {c['city']}", "telephone": PHONE_TEL, "email": EMAIL,
            "image": DOMAIN + "/assets/img/brand/reception-award.webp", "priceRange": "₴₴",
            "address": {"@type": "PostalAddress", "streetAddress": c["street"], "addressLocality": c["city"], "addressCountry": "UA"},
            "geo": {"@type": "GeoCoordinates", "latitude": c["geo"][0], "longitude": c["geo"][1]},
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "08:00", "closes": "20:00"}],
            "url": DOMAIN + c["contacts"]})
    org = {"@context": "https://schema.org", "@type": "Dentist", "name": "Yeremchuk Dental", "url": DOMAIN + "/",
           "logo": DOMAIN + "/assets/brand/logo-full.svg", "telephone": PHONE_TEL, "email": EMAIL, "foundingDate": "2019-03",
           "founder": {"@type": "Person", "name": "Володимир Олександрович Єремчук"},
           "address": locs[0]["address"], "geo": locs[0]["geo"], "openingHoursSpecification": locs[0]["openingHoursSpecification"],
           "image": locs[0]["image"], "priceRange": "₴₴",
           "aggregateRating": {"@type": "AggregateRating", "ratingValue": RATING, "reviewCount": RATING_N, "bestRating": "5"},
           "sameAs": [SOCIAL["instagram"], SOCIAL["facebook"]], "department": locs}
    return org


def crumbs_html(items):
    lis = []
    for i, (name, href) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            lis.append(f'<li><a href="{href}">{esc(name)}</a></li>')
    return f'<nav aria-label="Навігаційний ланцюжок"><ol class="crumbs">{"".join(lis)}</ol></nav>'


def crumbs_schema(items, path):
    el = []
    for i, (name, href) in enumerate(items):
        el.append({"@type": "ListItem", "position": i + 1, "name": name, "item": DOMAIN + (href or path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": el}


PAGES_OUT = {}


def page(path, title, desc, body, schema=None, og=None, cur=None, city=None, noindex=False):
    title = clean_title(title)
    if "Yeremchuk" not in title:
        title = f"{title} | Yeremchuk Dental"
    desc = re.sub(r"\s+", " ", desc or "").strip()
    if len(desc) > 300:
        desc = desc[:297].rsplit(" ", 1)[0] + "…"
    og_img = og or "/assets/img/brand/og-default.jpg"
    if not og_img.startswith("http"):
        og_img = DOMAIN + og_img
    sch = ""
    for s in ([clinic_schema()] if path == "/" else []) + (schema or []):
        sch += '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>"
    robots = '<meta name="robots" content="noindex,follow">' if noindex else ""
    data_city = f' data-city="{city}"' if city else ""
    doc = f'''<!doctype html>
<html lang="uk" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{DOMAIN}{path}">
<meta name="theme-color" content="#18222F">
<meta property="og:type" content="website"><meta property="og:locale" content="uk_UA"><meta property="og:site_name" content="Yeremchuk Dental">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOMAIN}{path}"><meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/montserrat-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/main.css?v={BUILD_V}">
<script src="/assets/js/config.js?v={BUILD_V}"></script>
{sch}
</head>
<body{data_city}>
<a class="skip" href="#main">Перейти до змісту</a>
{sprite()}
{header(cur or path)}
<main id="main">
{body}
</main>
{footer()}
{drawer()}
{modals()}
{mbar()}
<script src="/assets/js/main.js?v={BUILD_V}" defer></script>
<script src="/assets/js/analytics.js?v={BUILD_V}" defer></script>
</body>
</html>'''
    PAGES_OUT[path] = doc


BUILD_V = "1"


# --------------------------------------------------------------------------- shared sections

def sec_head(eyebrow, title, lead="", cls="", right=""):
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    inner = f'<span class="eyebrow">{esc(eyebrow)}</span><h2 class="h2">{title}</h2>{lead_html}'
    if right:
        return f'<div class="sec-head sec-head--row {cls}"><div class="stack" style="--s:16px">{inner}</div>{right}</div>'
    return f'<div class="sec-head {cls}">{inner}</div>'


def doctor_card(s, h="h3"):
    return (f'<a class="doc" href="/staff/{s["slug"]}/"><div class="doc__ph">{img(s["photo"], s["name"] + " — " + s["role"])}'
            f'<span class="doc__go">{ico("arrow-ur")}</span></div><{h}>{esc(s["name"])}</{h}><p>{esc(s["role"])}</p></a>')


def doctors_section(slugs=None, title="Лікарі, яким довіряють свою усмішку", eyebrow="Команда", sand=False):
    lst = [STAFF_BY[s] for s in slugs if s in STAFF_BY] if slugs else STAFF
    if not lst:
        return ""
    nav = (f'<div class="carousel__nav"><button class="cbtn" data-prev aria-label="Попередні">{ico("arrow-l")}</button>'
           f'<button class="cbtn" data-next aria-label="Наступні">{ico("arrow")}</button></div>') if len(lst) > 4 else \
        f'<a class="link" href="/staff/">Усі лікарі {ico("arrow")}</a>'
    head = sec_head(eyebrow, title, "Лікарі з багаторічним досвідом, які постійно навчаються на курсах і конференціях провідних фахівців.", right=nav)
    cards = "".join(f'<div>{doctor_card(s)}</div>' for s in lst)
    return (f'<section class="section{" section--sand" if sand else ""}"><div class="wrap">{head}'
            f'<div class="carousel rv" data-carousel><div class="carousel__track">{cards}</div></div>'
            + (f'<div class="mt"><a class="link" href="/staff/">Усі лікарі клініки {ico("arrow")}</a></div>' if len(lst) > 4 else "")
            + '</div></section>')


def review_card(r):
    initial = (r["name"] or "П")[0]
    date_ = f'<span>{esc(r.get("date", "").rstrip("."))}</span>' if r.get("date") else ""
    return (f'<article class="rev"><div class="rev__q" aria-hidden="true">“</div>{stars(r.get("rating", 5))}'
            f'<p>{esc(r["text"])}</p><button class="rev__more" type="button" hidden>Читати повністю</button>'
            f'<div class="rev__who"><span class="ava" aria-hidden="true">{esc(initial)}</span><div><b>{esc(r["name"] or "Пацієнт")}</b>{date_}</div></div></article>')


def reviews_section(items=None, sand=False):
    items = items or REVIEWS[:10]
    right = (f'<div class="flex"><div class="rating-big"><span class="rating-big__n">{RATING}</span><div>{stars()}<div class="small muted">{RATING_N} відгуків пацієнтів</div></div></div>'
             f'<div class="carousel__nav"><button class="cbtn" data-prev aria-label="Попередні відгуки">{ico("arrow-l")}</button><button class="cbtn" data-next aria-label="Наступні відгуки">{ico("arrow")}</button></div></div>')
    head = sec_head("Відгуки", 'Що кажуть <span class="serif accent">наші пацієнти</span>', right=right)
    cards = "".join(f"<div>{review_card(r)}</div>" for r in items)
    return (f'<section class="section{" section--sand" if sand else ""}"><div class="wrap">{head}'
            f'<div class="carousel carousel--3 rv" data-carousel><div class="carousel__track">{cards}</div></div>'
            f'<div class="flex mt"><a class="btn btn--ghost" href="/reviews/">Усі відгуки</a><a class="link" href="/reviews/#leave">Залишити відгук {ico("arrow")}</a></div></div></section>')


def steps_section(title="Як проходить перший візит", eyebrow="Перший візит", items=None, sand=False, lead=""):
    items = items or [
        {"title": "Огляд стану порожнини рота", "text": "Лікар уважно оглядає зуби та ясна, за потреби — знімок або КТ. Кожен діагноз підтверджується 3D-знімком, фото або відео."},
        {"title": "Консультація фахівців", "text": "За необхідності — консультація вузьких спеціалістів: терапевта, ортопеда, хірурга, ортодонта, пародонтолога."},
        {"title": "План лікування", "text": "Складаємо індивідуальний план і пояснюємо варіанти — без нав’язування зайвих процедур."},
        {"title": "Кошторис", "text": "Ви заздалегідь знаєте вартість: одна ціна на сайті та у чеку. Можлива розстрочка без переплат."},
    ]
    lis = "".join(f'<li class="step rv rv-d{min(i, 3)}"><b>{esc(s["title"])}</b><p>{esc(s["text"])}</p></li>' for i, s in enumerate(items))
    n = min(len(items), 4)
    return (f'<section class="section{" section--sand" if sand else ""}"><div class="wrap">{sec_head(eyebrow, title, lead)}'
            f'<ol class="steps" style="--n:{n}">{lis}</ol></div></section>')


def booking_section(title="Запишіться на консультацію", lead="Залиште контакти — ми зателефонуємо, відповімо на запитання та підберемо зручний час візиту.", selected="", city=None):
    clinics = "".join(
        f'<div class="cm">{ico("pin")}<div><b>{c["city"]}</b><span>{c["addr"]} · {HOURS}</span></div></div>' for c in CLINICS)
    return f'''<section class="section" id="booking"><div class="wrap"><div class="book rv">
<div class="book__aside">{lotus("lotus-bg")}<span class="eyebrow">Онлайн-запис</span><h2 class="h2 mt-s">{title}</h2><p class="mt-s" style="color:#B8C3CF">{lead}</p>
<div class="contacts-mini">
<div class="cm">{ico("phone")}<div><b><a href="tel:{PHONE_TEL}" data-loc="booking">{PHONE}</a></b><span>Запис за телефоном · {HOURS}</span></div></div>
{clinics}
<div class="cm">{ico("chat")}<div><b>Напишіть нам</b><span><a href="{SOCIAL["viber"]}">Viber</a> · <a href="{SOCIAL["telegram"]}" target="_blank" rel="noopener">Telegram</a> · <a href="{SOCIAL["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></span></div></div>
</div></div>
<div class="book__form">{lead_form("bk", selected=selected)}</div>
</div></div></section>'''


def faq_items(items):
    out = []
    for q in items:
        meta = f'<p class="qa__meta">Питання від: {esc(q["name"])}{" · " + esc(q["date"]) if q.get("date") else ""}</p>' if q.get("name") else ""
        out.append(f'<details class="qa"><summary>{esc(q["q"])}<span class="qa__pm">{ico("plus")}</span></summary><div class="qa__a">{fix_html(q["a"])}{meta}</div></details>')
    return "".join(out)


def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", q["a"])}} for q in items]}


def post_card(p, h="h3"):
    im = img(p["image"], p["title"]) if p["image"] else lotus("post__ph")
    d = p["date"]
    dd = f'{d[8:10]}.{d[5:7]}.{d[:4]}' if d else ""
    excerpt = re.sub("<[^>]+>", " ", p["html"])
    excerpt = re.sub(r"\s+", " ", excerpt).strip()[:180]
    return (f'<a class="post" href="{p["path"]}"><div class="post__img">{im}</div><time datetime="{d}">{dd}</time>'
            f'<{h}>{esc(p["title"])}</{h}><p>{esc(excerpt)}…</p></a>')


def cta_band(title="Не відкладайте здоров’я зубів", text="Лікування не стане ні дешевшим, ні менш болісним, якщо його відкладати. Запишіться на консультацію — лікар складе план і кошторис.", btn="Записатися на консультацію"):
    return f'''<section class="section section--tight"><div class="wrap"><div class="cta-band rv">{lotus("lotus-bg")}
<div><h2 class="h2">{title}</h2><p>{text}</p></div>
<div class="flex"><button class="btn btn--navy btn--lg" data-modal="m-book" data-source="cta-band">{esc(btn)}</button><a class="btn btn--light btn--lg" href="tel:{PHONE_TEL}" data-loc="cta-band">{ico("phone")}{PHONE}</a></div>
</div></div></section>'''


def offer_block():
    return f'''<div class="offer-wrap"><div class="offer rv"><div class="offer__pct">−20%</div><div><span class="badge badge--copper">Акція</span><h3 class="mt-s">Знижка на лікування для військових</h3>
<p>Yeremchuk Dental проводить невідкладне лікування гостробольових випадків для військовослужбовців ЗСУ та бійців інших підрозділів, а також надає їм 20% знижки на інші лікувальні послуги.</p></div>
<button class="btn btn--light" data-modal="m-book" data-service="Консультація" data-title="Скористатися знижкою −20% для військових" data-source="offer-zsu">Скористатися</button></div></div>'''


def ba_section(sand=False, title=None):
    cases = [{"title": p["title"], "direction": p["direction"], "before": p["before"], "after": p["after"]} for p in PORTFOLIO if p["before"]]
    if not cases:
        return ""
    c0 = cases[0]
    tabs = "".join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}">{esc(c["title"].split(",")[0])} · {esc(c["title"].split("Пацієнт")[-1].strip())}</button>' for i, c in enumerate(cases))
    data = esc(json.dumps(cases, ensure_ascii=False))
    w, h = IMG_SIZES.get(c0["after"].replace("/assets/img/", ""), (900, 675))
    return f'''<section class="section{" section--sand" if sand else ""}" data-ba-root data-cases="{data}"><div class="wrap ba-wrap">
<div class="ba rv"><img class="ba__after" src="{c0["after"]}" alt="{esc(c0["title"])} — після" width="{w}" height="{h}" loading="lazy">
<img class="ba__before" src="{c0["before"]}" alt="{esc(c0["title"])} — до" width="{w}" height="{h}" loading="lazy">
<span class="ba__tag ba__tag--b">До</span><span class="ba__tag ba__tag--a">Після</span><span class="ba__line"></span><span class="ba__knob">{ico("drag")}</span>
<input class="ba__range" type="range" min="0" max="100" value="50" aria-label="Порівняти фото до та після"></div>
<div><span class="eyebrow">Наші роботи</span><h2 class="h2 mt-s">{title or 'Красива і здорова посмішка — це <span class="serif accent">впевненість у собі</span>'}</h2>
<p class="lead mt-s">Реальні результати лікування пацієнтів клініки. Потягніть повзунок, щоб порівняти «до» і «після».</p>
<div class="ba-tabs" role="tablist" data-ba-tabs>{tabs}</div><p class="ba-cap"><b>{esc(c0["title"])}</b> · {esc(c0["direction"])}</p>
<div class="flex mt"><button class="btn" data-modal="m-book" data-source="before-after">Хочу таку усмішку</button><a class="link" href="/portfolio/">Усі роботи {ico("arrow")}</a></div></div>
</div></section>'''


def video_block(vid, poster, caption, alt):
    return (f'<button class="video" type="button" data-yt="{vid}" aria-label="Відтворити відео: {esc(caption)}">{img(poster, alt)}'
            f'<span class="video__play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z"/></svg></span>'
            f'<span class="video__cap">{esc(caption)}</span></button>')


# --------------------------------------------------------------------------- HOME

def build_home():
    feat = ["implantacziya-zubiv", "virivnyuvannya-prikusu"]
    cards = []
    for i, slug in enumerate(CAT_ORDER[:8]):
        c = CATS[slug]
        fp = from_price(slug)
        cls = "svc svc--feature" if slug in feat else "svc"
        cards.append(f'''<a class="{cls} rv rv-d{i % 3}" href="/service/{slug}/"><span class="svc__ic">{ico(c["icon"])}</span>
<h3>{esc(c["short"])}</h3><p>{esc(c["card"])}</p>
<div class="svc__foot"><span class="price-tag">Вартість<b>{esc(fp or "за консультацією")}</b></span><span class="arrow-c">{ico("arrow")}</span></div></a>''')
    rest = "".join(f'<li><a class="chip" href="/service/{s}/">{esc(CATS[s]["short"])}</a></li>' for s in CAT_ORDER[8:])
    cards.append(f'<div class="svc-more rv"><b class="h3">Також у клініці</b><ul>{rest}<li><a class="chip" href="/service/konsultacziya-stomatologa-onlajn/">Онлайн-консультація</a></li></ul><a class="link" href="/services/">Усі послуги та ціни {ico("arrow")}</a></div>')

    # price marquee
    pairs = [("Консультація", price_of("Консультація", "Експерес-консультація"), "/price-list/"),
             ("Імплантація", price_of("Хірургія", "Імплантація"), "/service/implantacziya-zubiv/"),
             ("Брекети", price_of("Вирівнювання прикусу (ортодонтія)", "Брекети"), "/service/virivnyuvannya-prikusu/"),
             ("Цирконієва коронка", price_of("Протезування (коронки, вініри)", "Цирконієва коронка"), "/service/protezuvannya-zubiv/zubni-koronky-v-ivano-frankivsku/czyrkoniyevi-koronky/"),
             ("Відбілювання Philips Zoom 4", price_of("Відбілювання зубів", "Відбілювання зубів апаратом"), "/service/vidbilyuvannya-zubiv/"),
             ("Професійна гігієна", price_of("Пародонтологія", "Професійна гігієна"), "/service/profesijna-gigiyena-porozhnini-rota/"),
             ("Пломбування", price_of("Лікування зубів", "Пломбування каріозної"), "/service/likuvannya-restavracziya-zubiv/plombuvannya-zubiv/"),
             ("Лікування 1 каналу", price_of("Лікування каналів", "Первинна ендо-обробка 1"), "/service/likuvannya-kanaliv/"),
             ("Видалення зуба", price_of("Хірургія", "Видалення зуба 1-го"), "/service/vidalennya-zubiv/")]
    pitems = "".join(f'<a href="{h}">{esc(n)} <em>{esc(price_text(p) if p["price"].startswith("від") else "від " + p["price"]) if n not in ("Відбілювання Philips Zoom 4",) else esc(p["price"])}</em></a>' for n, p, h in pairs if p)
    pricebar = f'<div class="pricebar" aria-label="Ціни на популярні послуги"><div class="pricebar__track">{pitems}{pitems.replace("<a ", "<a tabindex=\"-1\" aria-hidden=\"true\" ")}</div></div>'

    award_img = "/assets/img/brand/reception-award.webp"
    hero = f'''<section class="hero"><div class="wrap hero__grid">
<div class="hero__copy">
<span class="eyebrow">Стоматологія в Івано-Франківську та Чернівцях</span>
<h1 class="display">Сучасна стоматологія — <span class="serif accent">безболісно, якісно, стерильно</span></h1>
<p class="lead">Ми вважаємо, що стоматологічні послуги мають бути безболісні й безпечні. Комплексний підхід, фахові лікарі з багаторічним досвідом і новітнє обладнання — для найбільш естетичного та довготривалого результату.</p>
<div class="hero__actions"><button class="btn btn--lg" data-modal="m-book" data-source="hero">{ico("calendar")}Записатися на консультацію</button>
<a class="btn btn--ghost btn--lg" href="tel:{PHONE_TEL}" data-loc="hero">{ico("phone")}{PHONE}</a></div>
<div class="hero__trust">
<a class="trust" href="/reviews/"><span class="trust__ic">{ico("star")}</span><span><b>{RATING} / 5</b>{RATING_N} відгуків пацієнтів</span></a>
<a class="trust" href="/pro-nas/"><span class="trust__ic">{ico("award")}</span><span><b>«Вибір країни 2024»</b>Краща стоматологія Івано-Франківська</span></a>
<span class="trust"><span class="trust__ic">{ico("wallet")}</span><span><b>Розстрочка 0%</b>без переплат і застави</span></span>
</div></div>
<div class="hero__visual">{lotus("hero__lotus")}
<div class="hero__img">{img("/assets/img/brand/hero-treatment.webp", "Лікар-стоматолог Yeremchuk Dental під час прийому пацієнтки", lazy=False)}</div>
<div class="float float--award"><span class="float__ic">{ico("award")}</span><div><b>№1 Стоматологія року 2024</b><span>у м. Івано-Франківськ за версією аналітичного центру «Вибір Країни»</span></div></div>
<div class="float float--price"><span class="float__ic">{ico("calendar")}</span><div><b>Прийом у день звернення</b><span>{HOURS}</span></div></div>
</div></div></section>'''

    services = f'''<section class="section" id="services"><div class="wrap">
{sec_head("Послуги", 'Усі види стоматологічної допомоги <span class="serif accent">в одній клініці</span>', "Від профілактики та лікування до імплантації, протезування й ортодонтії. Прозорі ціни — одна вартість на сайті та у чеку.", right=f'<a class="btn btn--ghost" href="/price-list/">Повний прайс-лист</a>')}
<div class="svc-grid">{"".join(cards)}</div></div></section>'''

    pillars = f'''<section class="section section--navy">{lotus("navy-lotus")}<div class="wrap">
{sec_head("Наші принципи", 'Безболісно. Якісно. <span class="serif accent">Стерильно.</span>', "Три слова з нашого логотипа — це стандарт, який ми щодня дотримуємось у кожному кабінеті.")}
<div class="pillars">
<div class="pillar rv"><div class="pillar__n">01</div><h3>Безболісно</h3><p>Лікування в нас — це не страшно.</p><ul><li>Сучасна анестезія: спочатку аплікаційна, потім ін’єкційна</li><li>Седація (медикаментозний сон) для тих, хто відчуває сильний стрес</li><li>Лікування дітей уві сні</li></ul></div>
<div class="pillar rv rv-d1"><div class="pillar__n">02</div><h3>Якісно</h3><p>Комплексний підхід, а не вирішення локальної проблеми.</p><ul><li>Досвід лікарів — від 8 років</li><li>Цифрові відбитки та внутрішньоротове сканування</li><li>Лікування каналів під мікроскопом</li></ul></div>
<div class="pillar rv rv-d2"><div class="pillar__n">03</div><h3>Стерильно</h3><p>Чистота — запорука безпеки кожного пацієнта.</p><ul><li>Автоклав класу B для стерилізації інструментів</li><li>Індивідуальні крафт-пакети для кожного набору</li><li>Багатоетапне очищення та дезінфекція</li></ul></div>
</div></div></section>'''

    perks = f'''<section class="section section--tight"><div class="wrap"><div class="perks">
<div class="perk rv">{ico("doc")}<b>Одна ціна на сайті та у чеку</b><p>Кошторис узгоджуємо до початку лікування.</p></div>
<div class="perk rv rv-d1">{ico("wallet")}<b>Розстрочка без відсотків</b><p>Оформлення за 30 хвилин, перший внесок — від 0%.</p></div>
<div class="perk rv rv-d2">{ico("scan")}<b>Кожен діагноз достовірний</b><p>Підтверджуємо 3D-знімком, фото або відеозйомкою.</p></div>
<div class="perk rv rv-d3">{ico("heart")}<b>Особливі умови постійним</b><p>Акції та пропозиції для постійних пацієнтів.</p></div>
</div></div></section>'''

    about = f'''<section class="section section--sand"><div class="wrap split">
<div class="rv"><div class="award-card">{img("/assets/img/brand/award-certificate.webp", "Сертифікат «Вибір країни 2024» — Стоматологія року в м. Івано-Франківськ")}</div></div>
<div class="rv rv-d1"><span class="eyebrow">Про клініку</span>
<h2 class="h2 mt-s">Простір сучасної стоматології та <span class="serif accent">імплантації</span></h2>
<div class="stack mt" style="--s:14px"><p class="lead">Клініку створив лікар-стоматолог Володимир Єремчук у березні 2019 року. У 2023 році ми відкрили клініку в Чернівцях і змінили назву на Yeremchuk Dental.</p>
<p class="muted">Сьогодні це сучасний простір для вирішення всіх стоматологічних випадків: новітнє обладнання, фахові лікарі з багаторічним досвідом і тисячі усміхнених та вдячних пацієнтів. У червні 2024 року клініка отримала відзнаку «Вибір країни 2024» у номінації «Краща стоматологія м. Івано-Франківськ».</p></div>
<div class="facts"><div class="fact"><b>2019</b><span>рік заснування клініки</span></div><div class="fact"><b>2</b><span>клініки: Івано-Франківськ і Чернівці</span></div><div class="fact"><b>1500+</b><span>задоволених пацієнтів щороку</span></div></div>
<div class="flex mt"><a class="btn btn--navy" href="/pro-nas/">Більше про клініку</a><a class="link" href="/galereya/">Галерея клініки {ico("arrow")}</a></div></div>
</div></section>'''

    videos = f'''<section class="section"><div class="wrap">
{sec_head("Відео", 'Знайомтеся з клінікою <span class="serif accent">ближче</span>')}
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))">
<div class="rv">{video_block("74c_TL9dwn0", "/assets/img/brand/video-review.webp", "Відеовідгук пацієнта Дмитра", "Відгук пацієнта Дмитра про лікування")}<p class="mt-s muted">«Коли ти попадаєш до хорошого стоматолога, лікувати зуби — не страшно». <b>— Дмитро, пацієнт</b></p></div>
<div class="rv rv-d1">{video_block("it5TacICbgk", "/assets/img/brand/founder-interview.webp", "Інтерв’ю засновника клініки Володимира Єремчука", "Володимир Єремчук, засновник клініки")}<p class="mt-s muted">«Стоматологія — це не про гроші, а про здоровʼя». Засновник клініки у подкасті «Франківські теревені».</p></div>
</div></div></section>'''

    prices = []
    for n, p, h in pairs[:7]:
        prices.append(f'<tr><td><a href="{h}">{esc(n)}</a></td><td>{esc(p["price"] if p["price"].startswith("від") else p["price"])}</td></tr>')
    price_sec = f'''<section class="section section--sand"><div class="wrap split split--wide-left" style="align-items:start">
<div class="rv">{sec_head("Ціни", 'Прозорі ціни <span class="serif accent">без сюрпризів</span>', "Актуальні ціни клініки в Івано-Франківську. Точну вартість лікар визначить після огляду та складе кошторис.")}
<div class="pcard"><table class="ptable"><tbody>{"".join(prices)}</tbody></table>
<div class="flex mt"><a class="btn btn--navy" href="/price-list/">Увесь прайс-лист</a><a class="link" href="/price-list-chernivtsi/">Ціни в Чернівцях {ico("arrow")}</a></div></div></div>
<div class="rv rv-d1" style="display:grid;gap:20px">
<div class="install"><span class="eyebrow">Розстрочка</span><h3 class="h3">Лікування в розстрочку без відсотків і переплат</h3><ul>
<li>{ico("check")}Оформлення за 30 хвилин без застави</li><li>{ico("check")}Ви не переплачуєте ні гривні від вартості в прайсі</li><li>{ico("check")}Початковий внесок — від 0% на ваш розсуд</li></ul>
<button class="btn" data-modal="m-book" data-service="Консультація" data-title="Консультація щодо розстрочки" data-source="installment">Дізнатися про розстрочку</button></div>
{offer_block()}</div>
</div></section>'''

    faq_sec = f'''<section class="section"><div class="wrap split" style="align-items:start">
<div class="rv">{sec_head("Питання та відповіді", 'Відповідаємо на <span class="serif accent">часті запитання</span>', "Не знайшли відповідь? Поставте своє питання — лікар відповість особисто.")}
<div class="flex"><a class="btn btn--ghost" href="/faq/">Усі питання</a><a class="link" href="/chapu/">Відеовідповіді лікарів {ico("arrow")}</a></div></div>
<div class="faq rv rv-d1">{faq_items(FAQ[:5])}</div></div></section>'''

    posts = "".join(post_card(p) for p in POSTS[:3])
    blog = f'''<section class="section section--sand"><div class="wrap">
{sec_head("Корисне", 'Статті від <span class="serif accent">наших лікарів</span>', right=f'<a class="btn btn--ghost" href="/novini/">Усі статті</a>')}
<div class="posts rv">{posts}</div></div></section>'''

    body = (hero + pricebar + services + pillars + perks + ba_section(sand=True) + doctors_section() + steps_section(sand=True)
            + reviews_section() + about + videos + price_sec + faq_sec + blog + booking_section())
    page("/", "Стоматологія в Івано-Франківську — ціни на послуги | Yeremchuk Dental",
         "Стоматологічна клініка Yeremchuk Dental в Івано-Франківську та Чернівцях: лікування, видалення, протезування, імплантація зубів, вирівнювання прикусу. Сучасне цифрове обладнання, розстрочка 0%. Запис: 099-001-61-06.",
         body, og="/assets/img/brand/og-default.jpg")


# --------------------------------------------------------------------------- services hub

def build_services():
    cats = []
    for slug in CAT_ORDER:
        c = CATS[slug]
        path = f"/service/{slug}/"
        node = TREE_BY.get(path, {"children": []})
        kids = "".join(f'<li><a class="chip" href="{k["path"]}">{esc(k["name"])}</a></li>' for k in node["children"] if k["path"] in SVC)
        fp = from_price(slug)
        cats.append(f'''<article class="hub-cat rv"><div class="hub-cat__head"><span class="svc__ic">{ico(c["icon"])}</span><h2><a href="{path}">{esc(c["short"])}</a></h2>
{f'<span class="price-tag">Вартість<b>{esc(fp)}</b></span>' if fp else ""}</div><p class="muted small" style="margin-bottom:16px">{esc(c["card"])}</p><ul>{kids}<li><a class="chip" href="{path}" style="border-color:var(--teal);color:var(--teal-800)">Детальніше →</a></li></ul></article>''')
    consult = (f'<article class="hub-cat rv"><div class="hub-cat__head"><span class="svc__ic">{ico("chat")}</span><h2><a href="/service/konsultacziya-stomatologa/">Консультації</a></h2></div>'
               f'<ul><li><a class="chip" href="/service/konsultacziya-stomatologa/">Консультація стоматолога</a></li><li><a class="chip" href="/service/konsultacziya-stomatologa-onlajn/">Консультація стоматолога онлайн</a></li><li><a class="chip" href="/online/">Онлайн-консультація: як це працює</a></li></ul></article>')
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Послуги", None)])}
<span class="eyebrow">Послуги клініки</span><h1 class="h1 mt-s">Послуги стоматології</h1>
<p class="lead">Повний спектр стоматологічної допомоги для дорослих і дітей в Івано-Франківську та Чернівцях. Знайдіть потрібну послугу або запишіться на консультацію — лікар підбере оптимальне рішення.</p>
<div class="flex mt"><div class="hub-search" style="flex:1 1 360px">{ico("search")}<label class="sr-only" for="hub-q">Пошук послуги</label><input class="input" id="hub-q" type="search" placeholder="Пошук: імплант, брекети, коронка…" autocomplete="off"></div>
<a class="city-tabs" href="/services-chernivtsi/" style="display:inline-flex"><span class="is-active" style="padding:12px 18px;border-radius:12px">Івано-Франківськ</span><span style="padding:12px 18px">Чернівці</span></a></div></div></section>
<section class="section section--sand" style="padding-top:0"><div class="wrap"><div class="hub">{"".join(cats)}{consult}</div>
<p class="empty mt" id="hub-empty" hidden>Нічого не знайдено. Зателефонуйте нам — підкажемо: <a href="tel:{PHONE_TEL}"><b>{PHONE}</b></a></p></div></section>
{cta_band("Не знаєте, яка послуга вам потрібна?", "Почніть з консультації: лікар огляне, за потреби залучить вузьких фахівців, складе план лікування і кошторис.")}'''
    page("/services/", "Послуги стоматології в Івано-Франківську | Yeremchuk Dental",
         "Усі послуги стоматології Yeremchuk Dental: імплантація, протезування, брекети та елайнери, вініри, лікування зубів і каналів, дитяча стоматологія, гігієна, відбілювання. Запис: 099-001-61-06.",
         body, schema=[crumbs_schema([("Головна", "/"), ("Послуги", None)], "/services/")])


def build_services_cv():
    groups = []
    for c in TREE_CV["categories"]:
        kids = "".join(f'<li><a class="chip" href="{k["path"]}">{esc(k["name"])}</a></li>' for k in c["children"] if k["path"] in SVC)
        link = c["path"] if c["path"] in SVC else None
        title = f'<a href="{link}">{esc(c["name"])}</a>' if link else esc(c["name"])
        groups.append(f'<article class="hub-cat rv"><div class="hub-cat__head"><span class="svc__ic">{ico("tooth")}</span><h2>{title}</h2></div><ul>{kids}</ul></article>')
    singles = "".join(f'<li><a class="chip" href="{s["path"]}">{esc(s["name"])}</a></li>' for s in TREE_CV["singles"] if s["path"] in SVC)
    if singles:
        groups.append(f'<article class="hub-cat rv"><div class="hub-cat__head"><span class="svc__ic">{ico("tooth")}</span><h2>Інші послуги</h2></div><ul>{singles}</ul></article>')
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Чернівці", "/chernivtsi/"), ("Послуги", None)])}
<span class="eyebrow">Клініка в Чернівцях · вул. Руська, 237</span><h1 class="h1 mt-s">Послуги стоматології в Чернівцях</h1>
<p class="lead">Імплантація, протезування, брекети, вініри, лікування та видалення зубів у клініці Yeremchuk Dental у Чернівцях.</p>
<div class="flex mt"><a class="city-tabs" href="/services/" style="display:inline-flex"><span style="padding:12px 18px">Івано-Франківськ</span><span class="is-active" style="padding:12px 18px;border-radius:12px">Чернівці</span></a>
<a class="btn btn--ghost" href="/price-list-chernivtsi/">Ціни в Чернівцях</a></div></div></section>
<section class="section section--sand" style="padding-top:0"><div class="wrap"><div class="hub">{"".join(groups)}</div></div></section>
{booking_section("Запис у клініку в Чернівцях")}'''
    page("/services-chernivtsi/", "Послуги стоматології в Чернівцях | Yeremchuk Dental",
         "Послуги стоматології Yeremchuk Dental у Чернівцях: імплантація, протезування, брекети, вініри, лікування та видалення зубів. Вул. Руська, 237. Запис: 099-001-61-06.",
         body, city="Чернівці", schema=[crumbs_schema([("Головна", "/"), ("Чернівці", "/chernivtsi/"), ("Послуги", None)], "/services-chernivtsi/")])


# --------------------------------------------------------------------------- category & sub-service pages

def price_rows(cat_specs, prices=PRICES_IF, limit=14):
    rows = []
    for spec in cat_specs:
        for c in prices:
            if c["cat"] != spec["cat"]:
                continue
            for it in c["items"]:
                if spec.get("match") and not re.search(spec["match"], it["name"], re.I):
                    continue
                rows.append(it)
    seen, out = set(), []
    for r in rows:
        if r["name"] in seen:
            continue
        seen.add(r["name"])
        out.append(r)
    return out[:limit]


def price_table(rows, title="Вартість", city_link="/price-list/"):
    if not rows:
        return ""
    trs = "".join(f'<tr><td>{esc(r["name"])}</td><td>{esc(r["price"])}</td></tr>' for r in rows)
    return f'''<div class="pcard rv"><div class="flex" style="justify-content:space-between;margin-bottom:8px"><h2 class="h3">{esc(title)}</h2><span class="badge">Івано-Франківськ</span></div>
<table class="ptable"><tbody>{trs}</tbody></table>
<p class="small muted mt-s">Остаточну вартість лікар визначить після огляду. Одна ціна на сайті та у чеку.</p>
<div class="flex mt-s"><a class="link" href="{city_link}">Повний прайс-лист {ico("arrow")}</a></div></div>'''


def section_block(s, i):
    title = esc(s["title"])
    intro = f'<p class="lead" style="margin-top:-20px;margin-bottom:28px">{esc(s["intro"])}</p>' if s.get("intro") else ""
    sand = " section--sand" if i % 2 == 0 else ""
    if s["kind"] == "steps":
        return steps_section(title=title, eyebrow="Як це відбувається", items=s["items"], sand=bool(sand))
    if s["kind"] == "checks":
        lis = "".join(f'<li class="rv"><span class="tick">{ico("check")}</span><div><b>{esc(x["title"])}</b><p>{esc(x["text"])}</p></div></li>' for x in s["items"])
        return f'<section class="section{sand}"><div class="wrap">{sec_head("Переваги", title)}{intro}<ul class="checks">{lis}</ul></div></section>'
    if s["kind"] == "list":
        lis = "".join(f'<li class="rv"><span class="tick">{ico("check")}</span><div><b>{esc(x["title"])}</b><p>{esc(x["text"])}</p></div></li>' for x in s["items"])
        return f'<section class="section{sand}"><div class="wrap">{sec_head("Що ми лікуємо", title)}{intro}<ul class="checks">{lis}</ul></div></section>'
    n = 3 if len(s["items"]) % 3 == 0 or len(s["items"]) > 4 else (4 if len(s["items"]) == 4 else 2)
    cards = "".join(f'<div class="card rv rv-d{j % 3}"><span class="card__n">{j + 1:02d}</span><b>{esc(x["title"])}</b><p>{esc(x["text"])}</p></div>' for j, x in enumerate(s["items"]))
    return f'<section class="section{sand}"><div class="wrap">{sec_head("Методи", title)}{intro}<div class="cards" style="--n:{n}">{cards}</div></div></section>'


def build_category(slug):
    c = CATS[slug]
    path = f"/service/{slug}/"
    rec = SVC.get(path, {})
    h1 = rec.get("h1") or c["short"]
    node = TREE_BY.get(path, {"children": []})
    fp = from_price(slug)
    opt = CAT_TO_OPTION.get(slug, "")
    crumbs = [("Головна", "/"), ("Послуги", "/services/"), (c["short"], None)]
    bens = "".join(f'<li>{ico("check")}{esc(b)}</li>' for b in c["benefits"])
    side = f'''<aside class="side-card rv"><span class="eyebrow">Запис на огляд</span><h2 class="mt-s">Запишіться на консультацію</h2>
<p class="small muted">Огляд, план лікування та кошторис — за один візит.</p>
{f'<div class="price-tag">Вартість<b>{esc(fp)}</b></div>' if fp else '<div class="mt-s"></div>'}
{lead_form("sc", button="Записатися", selected=opt, with_city=True)}</aside>'''
    hero = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap phero__grid">
<div>{crumbs_html(crumbs)}<span class="eyebrow">{esc(c["short"])}</span><h1 class="h1 mt-s">{esc(h1)}</h1><p class="lead">{esc(c["lead"])}</p>
<ul class="benefits">{bens}</ul>
<div class="phero__actions"><a class="btn btn--ghost" href="tel:{PHONE_TEL}" data-loc="cat-hero">{ico("phone")}{PHONE}</a><a class="link" href="#prices">Дивитися ціни {ico("arrow")}</a></div></div>
{side}</div></section>'''
    blocks = "".join(section_block(s, i) for i, s in enumerate(c["sections"]))
    subs = "".join(f'<a class="sub rv" href="{k["path"]}">{esc(k["name"])}{ico("arrow")}</a>' for k in node["children"] if k["path"] in SVC)
    subs_sec = f'<section class="section"><div class="wrap">{sec_head("Напрями", "Детальніше про послуги")}<div class="subs">{subs}</div></div></section>' if subs else ""
    rows = price_rows(c["price_cats"])
    case = f'<div class="case rv mt"><span class="serif" aria-hidden="true">“</span><div><span class="eyebrow">Приклад нашої роботи</span><p class="mt-s">{esc(c["case"])}</p></div></div>' if c.get("case") else ""
    note = f'<div class="note mt">{ico("info")}<span>{esc(c["note"])}</span></div>' if c.get("note") else ""
    price_sec = f'''<section class="section section--sand" id="prices"><div class="wrap split split--wide-left" style="align-items:start">
<div>{price_table(rows, "Ціни: " + c["short"].lower())}{note}</div>
<div class="rv rv-d1" style="display:grid;gap:20px"><div class="install"><span class="eyebrow">Розстрочка</span><h3 class="h3">Спочатку здорові зуби — потім оплата</h3><ul>
<li>{ico("check")}Безпроцентна розстрочка, оформлення за 30 хвилин</li><li>{ico("check")}Без переплат від вартості в прайсі</li><li>{ico("check")}Перший внесок — від 0%</li></ul></div>
{case}</div></div></section>'''
    # article (SEO text) from the original page
    article = "".join(b["html"] for b in rec.get("blocks", []) if b["type"] == "article") or rec.get("html", "")
    article = fix_html(article)
    art_sec = ""
    if len(re.sub("<[^>]+>", "", article)) > 400:
        art_sec = f'<section class="section"><div class="wrap wrap--narrow"><div class="prose" data-more>{article}</div></div></section>'
    testi = rec.get("testimonials") or []
    revs = [{"name": t["name"], "date": t["date"], "text": t["text"], "rating": 5} for t in testi]
    rev_items = revs + [r for r in REVIEWS[:8] if r["text"] not in {x["text"] for x in revs}]
    body = (hero + blocks + price_sec + subs_sec + (doctors_section(c["doctors"], title="Лікарі напряму", eyebrow="Ваші лікарі") if c["doctors"] else "")
            + steps_section(sand=True) + reviews_section(rev_items[:9]) + art_sec + booking_section(selected=opt))
    title = rec.get("title") or f"{h1} — ціни | Yeremchuk Dental"
    desc = rec.get("desc") or c["lead"]
    page(path, title, desc, body, schema=[crumbs_schema(crumbs, path), {
        "@context": "https://schema.org", "@type": "MedicalProcedure", "name": h1, "description": c["lead"],
        "url": DOMAIN + path}], og=rec.get("og") or None)


def _stems(t):
    return {w[:5] for w in re.findall(r"[а-яіїєґ’'a-z0-9]+", t.lower())
            if (len(w) >= 4 or re.match(r"[a-z]{3}", w)) and w not in ("івано", "франківську", "чернівцях", "зубів", "зуба", "зубу")}


GENERIC_STEMS = {"ступе", "апара", "phili", "zoom", "капа", "від"}


def find_price_for(h1):
    n = h1.lower().replace("в івано-франківську", "").replace("в чернівцях", "").strip()
    H = _stems(n)
    if not H:
        return None
    best = None
    for cat, it in all_price_items(PRICES_IF):
        I = _stems(it["name"])
        if H <= I and (I - H) <= GENERIC_STEMS:
            if not best or len(it["name"]) < len(best["name"]):
                best = it
    return best


def parent_cat(path):
    parts = path.strip("/").split("/")
    if parts[0] == "service" and len(parts) >= 2 and parts[1] in CATS:
        return parts[1]
    return None


def build_subservice(path, rec):
    is_cv = path.startswith("/chernivtsi/")
    pc = parent_cat(path)
    h1 = rec.get("h1") or clean_title(rec.get("title", "")).split("|")[0].strip()
    if not h1:
        h1 = clean_title(rec["title"]).split(" - ")[0]
    crumbs = [("Головна", "/")]
    if is_cv:
        crumbs += [("Чернівці", "/chernivtsi/"), ("Послуги", "/services-chernivtsi/")]
        parts = path.strip("/").split("/")
        if len(parts) > 4:
            par = "/" + "/".join(parts[:4]) + "/"
            if par in SVC:
                crumbs.append((SVC[par]["h1"] or "Послуга", par))
    else:
        crumbs += [("Послуги", "/services/")]
        parts = path.strip("/").split("/")
        for k in range(2, len(parts)):
            par = "/" + "/".join(parts[:k]) + "/"
            if par in SVC and par != path:
                nm = CATS[parts[1]]["short"] if k == 2 and parts[1] in CATS else (SVC[par].get("h1") or "")
                crumbs.append((nm, par))
    crumbs.append((h1, None))
    html_ = fix_html(rec.get("html", ""))
    if not html_ and rec.get("blocks"):
        html_ = "".join(b["html"] for b in rec["blocks"] if b["type"] == "article")
    # pricing hint
    pr = None if is_cv else find_price_for(h1)
    price_hint = ""
    if pr:
        price_hint = f'<div class="price-tag">{esc(pr["name"])}<b>{esc(pr["price"])}</b></div>'
    opt = CAT_TO_OPTION.get(pc, "") if pc else ""
    city = "Чернівці" if is_cv else None
    plink = "/price-list-chernivtsi/" if is_cv else "/price-list/"
    side = f'''<aside class="side-card"><span class="eyebrow">{"Чернівці" if is_cv else "Запис на прийом"}</span><h2 class="mt-s">Запишіться на консультацію</h2>
<p class="small muted">Лікар огляне, пояснить варіанти лікування та складе кошторис.</p>
{price_hint or '<div class="mt-s"></div>'}
{lead_form("ss", button="Записатися", selected=opt)}
<p class="small muted mt-s center">або телефонуйте <a href="tel:{PHONE_TEL}" data-loc="sub-side"><b>{PHONE}</b></a></p></aside>'''
    # siblings
    sib_html = ""
    if pc and not is_cv:
        node = TREE_BY.get(f"/service/{pc}/", {"children": []})
        sibs = [k for k in node["children"] if k["path"] != path and k["path"] in SVC][:9]
        if sibs:
            sib_html = (f'<section class="section section--sand"><div class="wrap">{sec_head("Схожі послуги", "Також у напрямі «" + esc(CATS[pc]["short"]) + "»")}'
                        f'<div class="subs">{"".join(f"<a class=sub href={chr(34)}{k[chr(112)+chr(97)+chr(116)+chr(104)]}{chr(34)}>{esc(k[chr(110)+chr(97)+chr(109)+chr(101)])}{ico(chr(97)+chr(114)+chr(114)+chr(111)+chr(119))}</a>" for k in sibs)}</div>'
                        f'<div class="mt"><a class="link" href="/service/{pc}/">Усе про напрям «{esc(CATS[pc]["short"])}» {ico("arrow")}</a></div></div></section>')
    lead_txt = ""
    m = re.match(r"\s*(?:<h2>.*?</h2>\s*)?<p>(.*?)</p>", html_)
    hero = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}
<span class="eyebrow">{esc(CATS[pc]["short"]) if pc else ("Yeremchuk Dental · Чернівці" if is_cv else "Yeremchuk Dental")}</span><h1 class="h1 mt-s">{esc(h1)}</h1>
<div class="phero__actions"><button class="btn btn--lg" data-modal="m-book" data-service="{esc(opt)}" data-source="sub-hero">{ico("calendar")}Записатися на консультацію</button>
<a class="btn btn--ghost btn--lg" href="{plink}">Ціни</a></div></div></section>'''
    body = (hero + f'<section class="section" style="padding-top:clamp(40px,5vw,64px)"><div class="wrap article-grid"><article class="prose">{html_ or "<p>Детальну інформацію про послугу вам надасть лікар на консультації.</p>"}</article>{side}</div></section>'
            + sib_html + (doctors_section(CATS[pc]["doctors"], title="Лікарі напряму", eyebrow="Ваші лікарі") if pc and CATS[pc]["doctors"] and not is_cv else "")
            + reviews_section(sand=not sib_html) + cta_band())
    page(path, rec.get("title") or h1, rec.get("desc") or h1, body, schema=[crumbs_schema(crumbs, path)], og=rec.get("og") or None, city=city)


# --------------------------------------------------------------------------- price list

def build_prices(path, prices, city):
    cats = []
    nav = []
    for i, c in enumerate(prices):
        cid = f"c{i + 1}"
        nav.append(f'<a href="#{cid}">{esc(c["cat"])}</a>')
        rows = "".join(f'<div class="prow"><span>{esc(it["name"])}</span><span class="prow__p">{esc(it["price"])}</span></div>' for it in c["items"])
        cats.append(f'<section class="pcat" id="{cid}"><h2>{esc(c["cat"])}<span>{len(c["items"])} позицій</span></h2>{rows}</section>')
    is_cv = city == "Чернівці"
    tabs = (f'<div class="city-tabs" role="tablist"><a href="/price-list/" class="{"" if is_cv else "is-active"}" {"" if is_cv else "aria-current=page"}>Івано-Франківськ</a>'
            f'<a href="/price-list-chernivtsi/" class="{"is-active" if is_cv else ""}" {"aria-current=page" if is_cv else ""}>Чернівці</a></div>')
    crumbs = [("Головна", "/"), ("Ціни", None)] if not is_cv else [("Головна", "/"), ("Чернівці", "/chernivtsi/"), ("Ціни", None)]
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}
<span class="eyebrow">Прайс-лист · {esc(city)}</span><h1 class="h1 mt-s">Ціни на стоматологічні послуги{" в Чернівцях" if is_cv else ""}</h1>
<p class="lead">Одна ціна на сайті та у чеку. Точну вартість лікування лікар визначить після огляду та складе кошторис. Доступна безпроцентна розстрочка.</p>
<div class="flex mt">{tabs}<div class="hub-search" style="flex:1 1 320px">{ico("search")}<label class="sr-only" for="price-q">Пошук у прайсі</label><input class="input" id="price-q" type="search" placeholder="Знайти послугу в прайсі…" autocomplete="off"></div></div></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap plist">
<nav class="plist__nav" aria-label="Розділи прайсу">{"".join(nav)}</nav>
<div>{"".join(cats)}<p class="empty" id="price-empty" hidden>Нічого не знайдено. Уточніть вартість за телефоном <a href="tel:{PHONE_TEL}"><b>{PHONE}</b></a></p>
<div class="install mt"><span class="eyebrow">Розстрочка</span><h2 class="h3">Лікування в розстрочку без відсотків і переплат</h2><ul>
<li>{ico("check")}Оформлення за 30 хвилин без застави</li><li>{ico("check")}Ви не переплачуєте ні гривні від вартості в прайсі</li><li>{ico("check")}Початковий внесок — від 0% на ваш розсуд</li></ul></div></div>
</div></section>{booking_section("Розрахуємо вартість вашого лікування", "Залиште контакти — лікар зорієнтує за вартістю ще до візиту, а на консультації складе точний кошторис.")}'''
    title = ("Прайс стоматологічних послуг в Івано-Франківську — ціни | Yeremchuk Dental" if not is_cv
             else "Прайс-лист стоматологічних послуг у Чернівцях | Yeremchuk Dental")
    desc = ("Актуальні ціни стоматології Yeremchuk Dental в Івано-Франківську: консультація, лікування зубів і каналів, імплантація, видалення, протезування, брекети, відбілювання. Розстрочка 0%."
            if not is_cv else "Ціни стоматології Yeremchuk Dental у Чернівцях: консультація, лікування, імплантація, протезування, брекети. Вул. Руська, 237. Запис: 099-001-61-06.")
    page(path, title, desc, body, city=city, schema=[crumbs_schema(crumbs, path)])


# --------------------------------------------------------------------------- staff

def build_staff():
    cards = "".join(f'<div class="rv">{doctor_card(s, "h2")}</div>' for s in STAFF)
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Лікарі", None)])}
<span class="eyebrow">Команда клініки</span><h1 class="h1 mt-s">Наші лікарі</h1>
<p class="lead">Хірурги-імплантологи, ортодонти, ортопеди, терапевти та дитячі стоматологи. Наші лікарі постійно підвищують кваліфікацію на курсах провідних фахівців.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="team">{cards}</div></div></section>
{steps_section()}{booking_section("Запишіться до лікаря")}'''
    page("/staff/", "Стоматологи клініки Yeremchuk Dental, Івано-Франківськ",
         "Лікарі стоматології Yeremchuk Dental: хірурги-імплантологи, ортодонти, ортопеди, терапевти, дитячі стоматологи. Досвід від 8 років. Запис: 099-001-61-06.",
         body, schema=[crumbs_schema([("Головна", "/"), ("Лікарі", None)], "/staff/")])
    for s in STAFF:
        path = f'/staff/{s["slug"]}/'
        crumbs = [("Головна", "/"), ("Лікарі", "/staff/"), (s["name"], None)]
        certs = ""
        if s.get("certs"):
            items = "".join(f'<button type="button" data-zoom="{c}" data-alt="Сертифікат лікаря {esc(s["name"])}" aria-label="Збільшити сертифікат">{img(c, "Сертифікат лікаря " + s["name"])}</button>' for c in s["certs"])
            certs = f'<section class="section section--sand"><div class="wrap">{sec_head("Навчання", "Сертифікати та дипломи")}<div class="certs">{items}</div></div></section>'
        others = [x["slug"] for x in STAFF if x["slug"] != s["slug"]]
        prof = fix_html(s.get("html", ""))
        body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}
<div class="doctor-hero"><div class="doc__ph rv">{img(s["photo"], s["name"] + " — " + s["role"], lazy=False)}</div>
<div><span class="eyebrow">Лікар Yeremchuk Dental</span><h1 class="h1 mt-s">{esc(s["name"])}</h1><p class="lead">{esc(s["role"])}</p>
<div class="phero__actions"><button class="btn btn--lg" data-modal="m-book" data-title="Запис до лікаря: {esc(s["name"])}" data-source="doctor:{s["slug"]}">{ico("calendar")}Записатися до лікаря</button>
<a class="btn btn--ghost btn--lg" href="tel:{PHONE_TEL}" data-loc="doctor">{ico("phone")}{PHONE}</a></div>
<div class="prose mt-l">{prof}</div></div></div></div></section>
{certs}{doctors_section(others, title="Інші лікарі клініки", eyebrow="Команда")}{cta_band("Запишіться на консультацію", "Залиште заявку — адміністратор підбере зручний час прийому.")}'''
        page(path, s.get("title") or s["name"], s.get("desc") or s["role"], body, og=s["photo"],
             schema=[crumbs_schema(crumbs, path), {"@context": "https://schema.org", "@type": "Physician", "name": s["name"],
                                                   "description": s["role"], "image": DOMAIN + s["photo"], "url": DOMAIN + path,
                                                   "worksFor": {"@type": "Dentist", "name": "Yeremchuk Dental"}}])


# --------------------------------------------------------------------------- reviews / faq / chapu

def build_reviews():
    cards = "".join(f'<div class="rv">{review_card(r)}</div>' for r in REVIEWS)
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap phero__grid" style="align-items:end">
<div>{crumbs_html([("Головна", "/"), ("Відгуки", None)])}<span class="eyebrow">Відгуки</span><h1 class="h1 mt-s">Відгуки наших пацієнтів</h1>
<p class="lead">Подяки, враження та історії лікування пацієнтів Yeremchuk Dental. Ми вдячні за кожен відгук — вони допомагають нам ставати кращими.</p></div>
<div class="rating-big rv"><span class="rating-big__n">{RATING}</span><div>{stars()}<div class="small muted">Рейтинг клініки · {RATING_N} відгуків</div><a class="link mt-s" href="#leave">Залишити відгук {ico("arrow")}</a></div></div></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap">
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));margin-bottom:28px">
<div class="rv">{video_block("74c_TL9dwn0", "/assets/img/brand/video-review.webp", "Відеовідгук пацієнта Дмитра", "Відгук пацієнта Дмитра")}</div>
<div class="rev rv"><div class="rev__q">“</div>{stars()}<p>«Впевнено можу сказати — зуби можна лікувати без болю. Коли стоматолог може розказати і пояснити, в чому різниця матеріалів для пломб, лікування, — це дуже переконує, що це варто зробити». «Коли ти попадаєш до хорошого стоматолога, лікувати зуби — не страшно».</p><div class="rev__who"><span class="ava">Д</span><div><b>Дмитро</b><span>відеовідгук</span></div></div></div></div>
<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr))">{cards}</div></div></section>
<section class="section" id="leave"><div class="wrap split" style="align-items:start">
<div>{sec_head("Ваша думка важлива", 'Залиште <span class="serif accent">відгук</span>', "Поділіться враженнями від лікування. Номер телефону не відображатиметься на сайті.")}</div>
<div class="pcard">{lead_form("rv", button="Надіслати відгук", with_service=False, with_city=True, comment=True, kind="review", comment_label="Ваш відгук", comment_required=True)}</div></div></section>'''
    page("/reviews/", "Відгуки пацієнтів стоматології Yeremchuk Dental, Івано-Франківськ",
         "Відгуки пацієнтів про стоматологію Yeremchuk Dental: лікування, імплантація, протезування, дитяча стоматологія. Рейтинг 4.98/5.",
         body, schema=[crumbs_schema([("Головна", "/"), ("Відгуки", None)], "/reviews/")])


def build_faq():
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Питання та відповіді", None)])}
<span class="eyebrow">Питання та відповіді</span><h1 class="h1 mt-s">Відповіді стоматологів на ваші запитання</h1>
<p class="lead">Ви маєте питання? Ми з радістю відповімо на нього. Ось запитання, які пацієнти ставили нашим лікарям.</p>
<div class="flex mt"><a class="btn btn--ghost" href="/chapu/">{ico("video")}Відеовідповіді лікарів</a><a class="link" href="#ask">Поставити питання {ico("arrow")}</a></div></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap wrap--narrow"><div class="faq">{faq_items(FAQ)}</div></div></section>
<section class="section" id="ask"><div class="wrap split" style="align-items:start">
<div>{sec_head("Задати питання", 'Запитайте <span class="serif accent">лікаря</span>', "Опишіть ситуацію — лікар відповість. Номер телефону не відображатиметься на сайті.")}</div>
<div class="pcard">{lead_form("fq", button="Надіслати питання", with_service=False, with_city=False, comment=True, kind="question", comment_label="Ваше питання", comment_required=True)}</div></div></section>'''
    page("/faq/", "Відповіді на популярні питання в стоматології | Yeremchuk Dental",
         "Відповіді стоматологів Yeremchuk Dental на запитання пацієнтів: імплантація, протези, лікування під час вагітності, відбілювання. Задайте своє питання лікарю.",
         body, schema=[faq_schema(FAQ), crumbs_schema([("Головна", "/"), ("Питання та відповіді", None)], "/faq/")])


CHAPU = [
    ("1dezNI1gK0g", "Що краще: імплантація чи мостоподібний протез?", "Володимир Єремчук, лікар-хірург, імплантолог, засновник клініки"),
    ("btPeWt9QFkA", "Чи потрібно лікувати молочні зуби?", "Марина Любінець, дитячий лікар-стоматолог"),
    ("Ha3fmyFuByE", "Зуби мудрості. Поширені питання", ""),
    ("aln4ZCaDCr0", "Чи прижився зубний імплант?", "Олександр Шевцов, лікар-стоматолог-хірург"),
    ("hNP0NYK0nHQ", "Чи болісно встановлювати імплант?", ""),
    ("V_OfMp45yHw", "Як потрібно доглядати за брекетами?", "Діана Микицей, лікар-ортодонт"),
    ("5w9IFjSVrF0", "Як виправити прикус?", ""),
    ("OzVUPnT7AhQ", "Як часто потрібно відвідувати стоматолога?", "Тарас Волочій, лікар-стоматолог, ендодонт, ортопед"),
    ("gIbjiRyVGdE", "Які протипоказання до відбілювання зубів?", "Тарас Семенчук, лікар-стоматолог"),
]


def build_chapu():
    cards = []
    for vid, q, who in CHAPU:
        cards.append(f'''<article class="rv"><button class="video" type="button" data-yt="{vid}" aria-label="Відтворити відео: {esc(q)}" style="background:linear-gradient(135deg,var(--navy-900),var(--navy-700))">
<span class="video__play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z"/></svg></span></button>
<h2 class="h3 mt-s">{esc(q)}</h2>{f'<p class="small muted mt-s">Відповідає: {esc(who)}</p>' if who else ""}</article>''')
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Відеовідповіді лікарів", None)])}
<span class="eyebrow">ЧаПи</span><h1 class="h1 mt-s">Відповіді стоматологів на часті питання пацієнтів</h1>
<p class="lead">Короткі відео, у яких лікарі клініки простими словами пояснюють найпоширеніші стоматологічні питання.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:32px 24px">{"".join(cards)}</div></div></section>
{cta_band("Маєте власне питання?", "Запишіться на консультацію або поставте питання лікарю онлайн.", "Записатися на консультацію")}'''
    page("/chapu/", "ЧаПи — відповіді стоматологів на часті питання пацієнтів | Yeremchuk Dental",
         "Відеовідповіді лікарів Yeremchuk Dental: імплантація чи міст, молочні зуби, зуби мудрості, брекети, прикус, відбілювання.", body)


# --------------------------------------------------------------------------- portfolio, gallery

def build_portfolio():
    items = []
    for i, p in enumerate(PORTFOLIO):
        if not p["before"]:
            continue
        w, h = IMG_SIZES.get(p["after"].replace("/assets/img/", ""), (900, 675))
        items.append(f'''<figure class="rv" style="margin:0"><div class="ba"><img class="ba__after" src="{p["after"]}" alt="{esc(p["title"])} — після" width="{w}" height="{h}" loading="lazy">
<img class="ba__before" src="{p["before"]}" alt="{esc(p["title"])} — до" width="{w}" height="{h}" loading="lazy"><span class="ba__tag ba__tag--b">До</span><span class="ba__tag ba__tag--a">Після</span><span class="ba__line"></span><span class="ba__knob">{ico("drag")}</span>
<input class="ba__range" type="range" min="0" max="100" value="50" aria-label="Порівняти до і після: {esc(p["title"])}"></div>
<figcaption class="mt-s"><b>{esc(p["title"])}</b><br><span class="small muted">Напрям: {esc(p["direction"])}</span></figcaption></figure>''')
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Наші роботи", None)])}
<span class="eyebrow">Фото робіт</span><h1 class="h1 mt-s">Наші роботи: до і після</h1>
<p class="lead">Реальні результати лікування пацієнтів клініки: відбілювання, реставрація, імплантація та протезування. Потягніть повзунок на фото, щоб порівняти.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,460px),1fr));gap:36px 28px">{"".join(items)}</div></div></section>
{cta_band("Хочете собі таку усмішку?", "Запишіться на консультацію — лікар оцінить ваш випадок і запропонує оптимальне рішення.", "Хочу таку усмішку")}'''
    page("/portfolio/", "Наші роботи: фото до і після | Yeremchuk Dental, Івано-Франківськ",
         "Фото робіт стоматології Yeremchuk Dental до і після: відбілювання, реставрація, імплантація, металокераміка.", body,
         schema=[crumbs_schema([("Головна", "/"), ("Наші роботи", None)], "/portfolio/")])


def build_gallery():
    items = "".join(f'<button type="button" class="rv" data-zoom="{g["src"]}" data-alt="{esc(g["alt"])}" aria-label="Збільшити: {esc(g["alt"])}">{img(g["src"], g["alt"])}</button>'
                    for g in GALLERY if "00012" not in g["src"])
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Галерея", None)])}
<span class="eyebrow">Галерея</span><h1 class="h1 mt-s">Фото клініки</h1><p class="lead">Кабінети, обладнання та атмосфера стоматології Yeremchuk Dental.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap">
<div class="split mt" style="margin-bottom:40px"><div class="rv">{img("/assets/img/brand/reception-award.webp", "Рецепція клініки Yeremchuk Dental")}</div><div class="rv">{img("/assets/img/brand/team.webp", "Команда клініки Yeremchuk Dental")}</div></div>
<div class="gal">{items}</div></div></section>{cta_band()}'''
    page("/galereya/", "Галерея фото стоматології Yeremchuk Dental, Івано-Франківськ",
         "Фото стоматологічної клініки Yeremchuk Dental: кабінети, обладнання, зона очікування.", body)


# --------------------------------------------------------------------------- about

def build_about():
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap phero__grid" style="align-items:center">
<div>{crumbs_html([("Головна", "/"), ("Про клініку", None)])}<span class="eyebrow">Про нас</span><h1 class="h1 mt-s">Разом у майбутнє — <span class="serif accent">простір сучасної стоматології</span></h1>
<p class="lead">Лікування в нас — це не просто вирішення локальної проблеми, а комплексний підхід для досягнення найбільш естетичного і довготривалого результату.</p>
<div class="phero__actions"><button class="btn btn--lg" data-modal="m-book" data-source="about-hero">Записатися на консультацію</button><a class="btn btn--ghost btn--lg" href="/staff/">Наші лікарі</a></div></div>
<div class="rv">{img("/assets/img/brand/team.webp", "Команда лікарів Yeremchuk Dental", lazy=False, extra=' style="border-radius:var(--r-l)"')}</div></div></section>
<section class="section"><div class="wrap split" style="align-items:start">
<div class="rv">{sec_head("Історія клініки", 'Від однієї клініки — <span class="serif accent">до мережі</span>')}</div>
<div class="prose rv rv-d1"><p>Стоматологічна клініка Yeremchuk Dental створена лікарем-стоматологом <a href="/staff/eremchuk-volodimir/">Єремчуком Володимиром Олександровичем</a> у березні 2019 року як складова частина майбутнього медичного центру Royal Medicine. Центр імплантації та цифрової стоматології, косметологія, навчальний центр, зуботехнічна лабораторія — все це наша місія, концепт, який поетапно втілюється в реальність.</p>
<p>У 2023 році на етапі розширення та масштабування відбулось відкриття клініки в м. Чернівці, а також зміна назви на Yeremchuk Dental — простір сучасної стоматології та імплантації.</p>
<p>Сьогодні Yeremchuk Dental — це справді сучасний простір для вирішення всіх стоматологічних випадків. Новітнє обладнання, фахові лікарі з багаторічним досвідом, а ще тисячі усміхнених та вдячних пацієнтів.</p>
<p>Наша найбільша радість — бачити, як наші пацієнти посміхаються, несуть позитив і підкорюють нові вершини. А ми знаємо, як їм у цьому допомогти.</p></div></div></section>
<section class="section section--navy">{lotus("navy-lotus")}<div class="wrap split">
<div class="rv"><span class="eyebrow">Відзнака</span><h2 class="h2 mt-s">«Вибір країни 2024» — <span class="serif accent">Краща стоматологія м. Івано-Франківськ</span></h2>
<p class="mt" style="color:#B8C3CF">У червні 2024 року клініка Yeremchuk Dental отримала відзнаку «Вибір країни 2024» у номінації «Краща стоматологія м. Івано-Франківськ». Пишаємось високою оцінкою роботи наших фахівців, вдячні за довіру пацієнтів і щодня стаємо ще кращими для вас.</p></div>
<div class="rv rv-d1"><div class="award-card" style="background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.1)">{img("/assets/img/brand/award-certificate.webp", "Сертифікат «Вибір країни 2024»")}</div></div></div></section>
<section class="section"><div class="wrap split">
<div class="rv">{img("/assets/img/brand/clinic-corridor.webp", "Стерильна зона клініки Yeremchuk Dental", extra=' style="border-radius:var(--r-l);max-height:560px;object-fit:cover;width:100%"')}</div>
<div class="rv rv-d1"><span class="eyebrow">100% захист і безпека</span><h2 class="h2 mt-s">Чистота та стерильність — <span class="serif accent">запорука безпеки</span></h2>
<p class="lead mt-s">Чистота та стерильність — запорука безпеки надання стоматологічних послуг.</p>
<ul class="checks mt" style="grid-template-columns:1fr"><li><span class="tick">{ico("check")}</span><div><b>Автоклав класу B</b><p>Надсучасне обладнання для стерилізації інструментів.</p></div></li>
<li><span class="tick">{ico("check")}</span><div><b>Індивідуальні крафт-пакети</b><p>Усі інструменти упаковуються в індивідуальні пакети.</p></div></li>
<li><span class="tick">{ico("check")}</span><div><b>Договір і консультація</b><p>Укладаємо договір і проводимо консультацію перед виконанням процедур.</p></div></li></ul></div></div></section>
{steps_section(sand=True)}{doctors_section()}{reviews_section(sand=True)}{booking_section()}'''
    page("/pro-nas/", "Про нас — стоматологія Yeremchuk Dental, Івано-Франківськ",
         "Yeremchuk Dental — центр імплантації та цифрової стоматології, заснований у 2019 році. Клініки в Івано-Франківську та Чернівцях. Відзнака «Вибір країни 2024».",
         body, schema=[crumbs_schema([("Головна", "/"), ("Про клініку", None)], "/pro-nas/")])


# --------------------------------------------------------------------------- specials

def build_specials():
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Акції", None)])}
<span class="eyebrow">Знижки і кращі пропозиції</span><h1 class="h1 mt-s">Акційні пропозиції</h1>
<p class="lead">Діючі знижки та спеціальні умови клініки Yeremchuk Dental. Для постійних пацієнтів завжди є особливі акції та пропозиції.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap" style="display:grid;gap:20px">
<div class="split" style="gap:0;border-radius:var(--r-l);overflow:hidden;background:#fff;border:1px solid var(--line)">
<div>{img("/assets/img/brand/special-zsu.webp", "Знижка на лікування військових −20%", extra=' style="width:100%;height:100%;object-fit:cover"')}</div>
<div style="padding:clamp(24px,4vw,48px)"><span class="badge badge--copper">−20%</span><h2 class="h2 mt-s"><a href="/specials/zsu20/">Знижка на лікування військових</a></h2>
<p class="lead mt-s">Yeremchuk Dental проводить невідкладне лікування гостробольових випадків для військовослужбовців ЗСУ та бійців інших підрозділів, а також надає їм 20% знижки на інші лікувальні послуги.</p>
<div class="flex mt"><button class="btn btn--lg" data-modal="m-book" data-title="Скористатися знижкою −20% для військових" data-source="special-zsu">Скористатися</button><a class="link" href="/specials/zsu20/">Детальніше {ico("arrow")}</a></div></div></div>
<div class="install"><span class="eyebrow">Завжди діє</span><h2 class="h3">Безпроцентна розстрочка на лікування</h2><ul><li>{ico("check")}Оформлення за 30 хвилин без застави</li><li>{ico("check")}Без переплат від вартості в прайсі</li><li>{ico("check")}Перший внесок — від 0%</li></ul></div>
</div></section>
<section class="section"><div class="wrap split" style="align-items:start"><div>{sec_head("Не пропустіть", 'Дізнавайтеся першим про <span class="serif accent">акційні пропозиції</span>', "Залиште номер — повідомимо про нові знижки та спеціальні пропозиції.")}</div>
<div class="pcard">{lead_form("sp", button="Підписатися на акції", with_service=False, kind="specials")}</div></div></section>'''
    page("/specials/", "Акційні пропозиції | Стоматологія Yeremchuk Dental",
         "Акції стоматології Yeremchuk Dental: знижка −20% на лікування для військових, безпроцентна розстрочка на лікування.", body,
         schema=[crumbs_schema([("Головна", "/"), ("Акції", None)], "/specials/")])
    crumbs = [("Головна", "/"), ("Акції", "/specials/"), ("Знижка для військових −20%", None)]
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap phero__grid">
<div>{crumbs_html(crumbs)}<span class="badge badge--copper">Акція</span><h1 class="h1 mt-s">Знижка на лікування військових «−20%»</h1>
<p class="lead">Yeremchuk Dental проводить невідкладне лікування гостробольових випадків для військовослужбовців ЗСУ та бійців інших підрозділів, а також надає їм 20% знижки на інші лікувальні послуги.</p>
<div class="mt">{img("/assets/img/brand/special-zsu.webp", "Знижка для військових", extra=' style="border-radius:var(--r-l)"')}</div></div>
<aside class="side-card"><h2>Скористатися знижкою</h2><p class="small muted">Залиште контакти — ми зателефонуємо та узгодимо час.</p><div class="mt-s"></div>{lead_form("zs", button="Записатися зі знижкою", kind="special-zsu20")}</aside></div></section>{reviews_section(sand=True)}'''
    page("/specials/zsu20/", "Знижка на лікування військових −20% | Yeremchuk Dental",
         "Невідкладне лікування гостробольових випадків для військовослужбовців ЗСУ та знижка 20% на інші лікувальні послуги в Yeremchuk Dental.", body, schema=[crumbs_schema(crumbs, "/specials/zsu20/")])


# --------------------------------------------------------------------------- contacts & chernivtsi

def clinic_card(c, open_map=False):
    return f'''<article class="clinic rv"><div class="clinic__map"><button type="button" data-map="{c["map"]}" data-title="Карта: Yeremchuk Dental, {c["city"]}">{ico("pin")}<span>Показати на карті</span></button></div>
<div class="clinic__body"><h2 class="h3">{c["city"]}</h2>
<div class="clinic__row">{ico("pin")}<span>{c["city"]}, {c["addr"]}<br><a class="link" href="{c["route"]}" target="_blank" rel="noopener">Прокласти маршрут {ico("arrow-ur")}</a></span></div>
<div class="clinic__row">{ico("phone")}<a href="tel:{PHONE_TEL}" data-loc="clinic-{c["key"]}"><b>{PHONE}</b></a></div>
<div class="clinic__row">{ico("clock")}<span>{HOURS}</span></div>
<div class="clinic__row">{ico("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div class="flex"><button class="btn" data-modal="m-book" data-source="clinic-{c["key"]}">Записатися</button><a class="btn btn--ghost" href="{c["prices"]}">Ціни</a></div></div></article>'''


def messengers():
    return f'''<div class="msgs"><a class="msg" href="{SOCIAL["viber"]}">{ico("viber")}Viber</a><a class="msg" href="{SOCIAL["telegram"]}" target="_blank" rel="noopener">{ico("telegram")}Telegram</a>
<a class="msg" href="{SOCIAL["whatsapp"]}" target="_blank" rel="noopener">{ico("whatsapp")}WhatsApp</a><a class="msg" href="{SOCIAL["instagram"]}" target="_blank" rel="noopener">{ico("instagram")}Instagram</a><a class="msg" href="{SOCIAL["facebook"]}" target="_blank" rel="noopener">{ico("facebook")}Facebook</a></div>'''


def build_contacts():
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Контакти", None)])}
<span class="eyebrow">Контакти</span><h1 class="h1 mt-s">Контакти клінік Yeremchuk Dental</h1>
<p class="lead">Дві клініки — в Івано-Франківську та Чернівцях. Запис за телефоном <a href="tel:{PHONE_TEL}" data-loc="contacts-lead"><b>{PHONE}</b></a>, {HOURS.lower()}.</p>
<div class="mt">{messengers()}</div></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="clinics">{"".join(clinic_card(c) for c in CLINICS)}</div></div></section>
{booking_section()}'''
    page("/contacts/", "Контакти — стоматологія Yeremchuk Dental, Івано-Франківськ",
         "Контакти Yeremchuk Dental: Івано-Франківськ, вул. Військова, 1; Чернівці, вул. Руська, 237. Телефон 099-001-61-06, графік Пн–Сб 8:00–20:00.",
         body, schema=[crumbs_schema([("Головна", "/"), ("Контакти", None)], "/contacts/")])
    cv = CLINICS[1]
    crumbs = [("Головна", "/"), ("Чернівці", "/chernivtsi/"), ("Контакти", None)]
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}
<span class="eyebrow">Чернівці</span><h1 class="h1 mt-s">Контакти клініки в Чернівцях</h1><p class="lead">Чернівці, вул. Руська, 237 · {HOURS} · <a href="tel:{PHONE_TEL}"><b>{PHONE}</b></a></p>
<div class="mt">{messengers()}</div></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="clinics">{clinic_card(cv)}{clinic_card(CLINICS[0])}</div></div></section>{booking_section("Запис у клініку в Чернівцях")}'''
    page("/chernivtsi/kontakty-chernivczi/", "Контакти | Стоматологія Yeremchuk Dental, Чернівці",
         "Yeremchuk Dental у Чернівцях: вул. Руська, 237. Телефон 099-001-61-06, графік Пн–Сб 8:00–20:00.", body, city="Чернівці", schema=[crumbs_schema(crumbs, "/chernivtsi/kontakty-chernivczi/")])


def build_chernivtsi():
    rec = SVC  # noqa
    cv_svcs = [("Імплантація зубів", "/chernivtsi/service/implantacziya-zubiv-chernivtsi/", "implant"),
               ("Протезування зубів", "/chernivtsi/service/protezuvannya-zubiv-chernivczi/", "crown"),
               ("Видалення зубів", "/chernivtsi/service/vydalennya-zubiv/", "extraction"),
               ("Вініри", "/chernivtsi/service/viniry/", "veneer"),
               ("Брекети", "/chernivtsi/service/brekety/", "braces"),
               ("Елайнери", "/chernivtsi/service/elajnery/", "smile"),
               ("Дитяча стоматологія", "/chernivtsi/service/dytyacha-stomatologiya/", "kids"),
               ("Пломбування зубів", "/chernivtsi/service/likuvannya-zubiv/plombuvannya-zubiv/", "tooth")]
    cards = "".join(f'<a class="svc rv" href="{p}" style="min-height:0"><span class="svc__ic">{ico(i)}</span><h3>{esc(n)}</h3><div class="svc__foot"><span class="price-tag">Детальніше</span><span class="arrow-c">{ico("arrow")}</span></div></a>' for n, p, i in cv_svcs if p in SVC)
    pr = [("Консультація", price_of("Консультація", "Консультація", PRICES_CV)), ("Імплантація", price_of("Хірургія", "Імплантація", PRICES_CV)),
          ("Брекети", price_of("Вирівнювання прикусу (ортодонтія)", "Брекети", PRICES_CV)), ("Цирконієва коронка", price_of("Протезування (коронки, вініри)", "Цирконієва", PRICES_CV)),
          ("Пломбування", price_of("Лікування зубів", "Пломбування", PRICES_CV)), ("Професійна гігієна", price_of("Пародонтологія", "Професійна", PRICES_CV))]
    trs = "".join(f'<tr><td>{esc(n)}</td><td>{esc(p["price"])}</td></tr>' for n, p in pr if p)
    art = fix_html(PAGES.get("/chernivtsi/", {}).get("html", ""))
    body = f'''<section class="hero"><div class="wrap hero__grid">
<div class="hero__copy"><span class="eyebrow">Yeremchuk Dental · Чернівці</span>
<h1 class="display">Стоматологія в Чернівцях — <span class="serif accent">для всієї родини</span></h1>
<p class="lead">Зубна клініка Yeremchuk Dental у Чернівцях — місце, де лікування зубів стає доступним, зрозумілим і комфортним для всієї родини. Комплексний підхід до лікування і профілактики.</p>
<div class="hero__actions"><button class="btn btn--lg" data-modal="m-book" data-source="cv-hero">{ico("calendar")}Записатися в Чернівцях</button><a class="btn btn--ghost btn--lg" href="tel:{PHONE_TEL}" data-loc="cv-hero">{ico("phone")}{PHONE}</a></div>
<div class="hero__trust"><span class="trust"><span class="trust__ic">{ico("pin")}</span><span><b>вул. Руська, 237</b>Чернівці</span></span><span class="trust"><span class="trust__ic">{ico("clock")}</span><span><b>{HOURS}</b>графік роботи</span></span><span class="trust"><span class="trust__ic">{ico("wallet")}</span><span><b>Розстрочка 0%</b>без переплат</span></span></div></div>
<div class="hero__visual">{lotus("hero__lotus")}<div class="hero__img">{img("/assets/img/brand/reception-award.webp", "Клініка Yeremchuk Dental", lazy=False, extra=' style="object-position:85% 50%"')}</div></div></div></section>
<section class="section"><div class="wrap">{sec_head("Послуги в Чернівцях", 'Що ми лікуємо <span class="serif accent">у Чернівцях</span>', right=f'<a class="btn btn--ghost" href="/services-chernivtsi/">Усі послуги</a>')}<div class="svc-grid svc-grid--4">{cards}</div></div></section>
<section class="section section--sand"><div class="wrap split split--wide-left" style="align-items:start"><div class="pcard rv"><div class="flex" style="justify-content:space-between"><h2 class="h3">Ціни в Чернівцях</h2><span class="badge">Чернівці</span></div><table class="ptable mt-s"><tbody>{trs}</tbody></table><div class="flex mt"><a class="btn btn--navy" href="/price-list-chernivtsi/">Увесь прайс-лист</a></div></div>
<div class="rv" style="display:grid;gap:20px">{offer_block()}</div></div></section>
{ba_section()}{steps_section(sand=True)}{reviews_section()}
{f'<section class="section section--sand"><div class="wrap wrap--narrow"><div class="prose" data-more>{art}</div></div></section>' if len(art) > 400 else ""}
{booking_section("Запис у клініку в Чернівцях")}'''
    page("/chernivtsi/", "Стоматологія в Чернівцях | Yeremchuk Dental",
         "Стоматологія Yeremchuk Dental у Чернівцях: імплантація, протезування, брекети, відбілювання. Вул. Руська, 237. Зручне розташування, прозорі ціни, турботливий підхід.",
         body, city="Чернівці")


# --------------------------------------------------------------------------- simple content pages

def simple_page(path, h1, eyebrow, lead, html_body, title, desc, aside=True, extra=""):
    crumbs = [("Головна", "/"), (h1 if len(h1) < 40 else eyebrow, None)]
    side = f'<aside class="side-card"><span class="eyebrow">Запис</span><h2 class="mt-s">Запишіться на консультацію</h2><div class="mt-s"></div>{lead_form("sp" + str(abs(hash(path)) % 1000), button="Записатися")}</aside>' if aside else ""
    grid = "article-grid" if aside else "wrap--narrow"
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}<span class="eyebrow">{esc(eyebrow)}</span><h1 class="h1 mt-s">{h1}</h1>{f'<p class="lead">{lead}</p>' if lead else ""}</div></section>
<section class="section" style="padding-top:clamp(40px,5vw,64px)"><div class="wrap {grid}"><div class="prose">{html_body}</div>{side}</div></section>{extra}'''
    page(path, title, desc, body, schema=[crumbs_schema(crumbs, path)])


def build_misc():
    t = PAGES["/stomatologichniy-turyzm/"]
    simple_page("/stomatologichniy-turyzm/", "Стоматологічний туризм", "Пацієнтам з інших міст і країн",
                "Високоякісне лікування, доступні ціни та знайомство з красою Карпат. Плануємо лікування ще до вашого приїзду.",
                fix_html(t["html"]), t["title"], t["desc"], extra=steps_section(title="Як спланувати лікування дистанційно", eyebrow="Онлайн", items=[
                    {"title": "Онлайн-консультація", "text": "Надсилаєте знімки або КТ і спілкуєтесь з лікарем зручним способом зв’язку."},
                    {"title": "Попередній план", "text": "Лікар складає попередній план лікування, терміни та вартість."},
                    {"title": "Візит у клініку", "text": "Приїжджаєте у зручний час — повторна очна консультація безкоштовна."},
                    {"title": "Лікування", "text": "Ми адаптуємося до ваших термінів перебування в Україні."}], sand=True) + cta_band())
    v = PAGES["/vakansiyi/"]
    vh = fix_html(v["html"]) + f'<p>Якщо ви професіонал своєї справи з досвідом роботи від 5 років, знаєте сучасні протоколи надання стоматологічної допомоги, постійно вдосконалюєте навички на симпозіумах, конференціях і курсах — надсилайте резюме на <a href="mailto:{EMAIL}">{EMAIL}</a> або телефонуйте <a href="tel:{PHONE_TEL}">{PHONE}</a>.</p>'
    vh = re.sub(r"<p>Якщо Ви професіонал.*?</p>", "", vh, count=1, flags=re.S) if vh.count("Якщо") > 1 else vh
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Вакансії", None)])}<span class="eyebrow">Кар’єра</span><h1 class="h1 mt-s">Вакансії</h1><p class="lead">Стоматологія Yeremchuk Dental розширює колектив.</p></div></section>
<section class="section" style="padding-top:clamp(40px,5vw,64px)"><div class="wrap article-grid"><div class="prose">{vh}</div>
<aside class="side-card"><span class="eyebrow">Відгукнутися</span><h2 class="mt-s">Залиште контакти</h2><p class="small muted">Або надішліть резюме на <a href="mailto:{EMAIL}">{EMAIL}</a></p><div class="mt-s"></div>{lead_form("vk", button="Надіслати", with_service=False, with_city=True, comment=True, kind="vacancy", comment_label="Посада, досвід, посилання на резюме")}</aside></div></section>'''
    page("/vakansiyi/", v["title"], v["desc"], body, schema=[crumbs_schema([("Головна", "/"), ("Вакансії", None)], "/vakansiyi/")])

    pp = PAGES["/privacy-policy/"]
    ph = fix_html(pp["html"]).replace("https://royal.if.ua", DOMAIN)
    simple_page("/privacy-policy/", "Політика конфіденційності", "Документи", "", ph, pp["title"], pp["desc"] or "Політика конфіденційності сайту Yeremchuk Dental.", aside=False)

    # online consultation
    online_html = f'''<p>Дистанційна консультація — новітній спосіб, що став можливим з поширенням сучасних технологій відеозв’язку та комунікації з будь-якого місця на планеті.</p>
<p>Якщо ви перебуваєте не в Івано-Франківську або навіть не в Україні, але вам до вподоби фаховість лікарів, відгуки наших пацієнтів, методики та умови лікування — можна пройти попередню діагностику, скласти попередній план лікування, зрозуміти час, який знадобиться, та вартість. У зручний для вас час пацієнт відвідує клініку, проходить повторну консультацію (вона вже безкоштовна) та розпочинає лікування.</p>
<p>Консультація проходить зі спеціалістом за напрямом захворювання. Важливо мати діагностичні матеріали (знімки, КТ), які можна завантажити в хмару та надіслати лікарю, — це дає до 90% інформативності та точності постановки діагнозу. Спілкування — будь-яким зручним способом: Viber, Telegram, WhatsApp, Zoom, Skype, Facebook Messenger, Google Meet або звичайний телефонний дзвінок.</p>
<h2>Коли вам може бути корисна онлайн-консультація</h2>
<ul><li>Ви відчули реакцію на холодне або гаряче</li><li>Ви відчули біль при накушуванні</li><li>Ви бажаєте виправити прикус</li><li>Ви втратили 1 або кілька зубів і хочете відновити їх</li><li>У вас час від часу виникає зубний біль</li><li>У вас з’явився набряк або ви відчули його язиком</li><li>Вам цікаві інші стоматологічні послуги</li></ul>
<h2>Як проходить онлайн-консультація</h2>
<ol><li>Ви записуєтеся на консультацію через форму на сайті.</li><li>З вами зв’яжеться наш лікар-стоматолог.</li><li>За 5 хвилин до консультації адміністратор клініки дзвонить і попереджає про початок.</li><li>Лікар-стоматолог телефонує вам і проводить консультацію.</li><li>Тривалість консультації — від 20 хвилин до 1 години.</li><li>Після консультації ви можете запланувати візит у зручний час.</li></ol>
<h2>Що ми не робимо на онлайн-консультації</h2>
<p>Ми не ставимо діагноз, але збираємо первинну інформацію. Ми не проводимо лікування, але можемо порадити щось для зменшення зубного болю.</p>
<p>Якщо у вас є панорамний знімок або комп’ютерна томографія, ви можете надіслати їх під час запису через файлообмінник — лікар вивчить їх до консультації.</p>
<h2>Вартість</h2>
<p>Вартість онлайн-консультації — {esc(price_of("Консультація", "On-line")["price"])} (згідно з <a href="/price-list/">прайс-листом</a>). Наступна очна консультація в клініці — <strong>безкоштовна</strong>.</p>'''
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap phero__grid">
<div>{crumbs_html([("Головна", "/"), ("Онлайн-консультація", None)])}<span class="eyebrow">Дистанційно · з будь-якої точки світу</span><h1 class="h1 mt-s">Онлайн-консультація стоматолога</h1>
<p class="lead">Попередня діагностика, план лікування, терміни та вартість — ще до візиту в клініку. Наступна очна консультація — безкоштовна.</p>
<ul class="benefits"><li>{ico("video")}Viber, Telegram, Zoom, Google Meet або телефон</li><li>{ico("clock")}Від 20 хвилин до 1 години</li><li>{ico("scan")}Можна надіслати знімки або КТ</li><li>{ico("wallet")}Очна консультація після — безкоштовно</li></ul></div>
<aside class="side-card"><span class="eyebrow">Запис онлайн</span><h2 class="mt-s">Запис на онлайн-консультацію</h2><div class="mt-s"></div>{lead_form("on", button="Записатися онлайн", selected="Консультація", kind="online", comment=True, comment_label="Що вас турбує? Зручний спосіб зв’язку")}</aside></div></section>
<section class="section"><div class="wrap wrap--narrow"><div class="prose">{online_html}</div></div></section>{reviews_section(sand=True)}'''
    page("/online/", "Онлайн-консультація стоматолога | Yeremchuk Dental",
         "Дистанційна консультація стоматолога Yeremchuk Dental: попередня діагностика, план і вартість лікування до візиту. Viber, Telegram, Zoom, телефон.", body,
         schema=[crumbs_schema([("Головна", "/"), ("Онлайн-консультація", None)], "/online/")])

    # thank-you & 404
    body = f'''<section class="phero" style="min-height:60vh;display:grid;place-items:center;text-align:center"><div class="wrap wrap--narrow">
<div class="form-success" style="display:grid"><div class="ok-ic">{ico("check")}</div><h1 class="h1">Дякуємо за звернення!</h1>
<p class="lead">Адміністратор зателефонує вам найближчим часом. Якщо питання термінове — телефонуйте <a href="tel:{PHONE_TEL}"><b>{PHONE}</b></a>.</p>
<div class="flex" style="justify-content:center"><a class="btn" href="/">На головну</a><a class="btn btn--ghost" href="/novini/">Корисні статті</a></div></div></div></section>'''
    page("/dyakuyu/", "Дякуємо | Yeremchuk Dental", "Дякуємо за звернення до Yeremchuk Dental.", body, noindex=True)
    body = f'''<section class="phero" style="min-height:60vh;display:grid;place-items:center;text-align:center"><div class="wrap wrap--narrow">
<span class="eyebrow">Помилка 404</span><h1 class="h1 mt-s">Сторінку не знайдено</h1><p class="lead" style="margin:18px auto 0">Можливо, її було переміщено. Скористайтеся меню або перейдіть до основних розділів.</p>
<div class="flex mt" style="justify-content:center"><a class="btn" href="/">На головну</a><a class="btn btn--ghost" href="/services/">Послуги</a><a class="btn btn--ghost" href="/price-list/">Ціни</a><a class="btn btn--ghost" href="/contacts/">Контакти</a></div></div></section>'''
    page("/404.html", "Сторінку не знайдено | Yeremchuk Dental", "Сторінку не знайдено.", body, noindex=True)


# --------------------------------------------------------------------------- blog

def build_blog():
    cards = "".join(f'<div class="rv">{post_card(p, "h2")}</div>' for p in POSTS)
    body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html([("Головна", "/"), ("Статті та новини", None)])}
<span class="eyebrow">Блог клініки</span><h1 class="h1 mt-s">Статті та новини</h1><p class="lead">Корисні статті від лікарів Yeremchuk Dental та новини клініки.</p></div></section>
<section class="section section--sand" style="padding-top:clamp(32px,4vw,56px)"><div class="wrap"><div class="posts" style="gap:40px 24px">{cards}</div></div></section>{cta_band()}'''
    page("/novini/", "Статті та новини | Yeremchuk Dental", "Корисні статті від стоматологів Yeremchuk Dental: імплантація, лікування під наркозом, брекети, вініри, гігієна, новини клініки.", body)
    for i, p in enumerate(POSTS):
        crumbs = [("Головна", "/"), ("Статті", "/novini/"), (p["title"], None)]
        d = p["date"]
        dd = f'{d[8:10]}.{d[5:7]}.{d[:4]}' if d else ""
        hero_img = (f'<figure class="post-cover">{img(p["image"], p["title"], lazy=False)}</figure>') if p["image"] else ""
        related = [x for x in POSTS if x["slug"] != p["slug"]][:3]
        html_ = fix_html(p["html"])
        side = f'<aside class="side-card"><span class="eyebrow">Консультація</span><h2 class="mt-s">Маєте схожу ситуацію?</h2><p class="small muted">Запишіться — лікар огляне і порадить оптимальне рішення.</p><div class="mt-s"></div>{lead_form("ps", button="Записатися")}</aside>'
        body = f'''<section class="phero">{lotus("lotus-bg")}<div class="wrap">{crumbs_html(crumbs)}<time class="eyebrow" datetime="{d}">{dd}</time>
<h1 class="h1 mt-s" style="max-width:900px">{esc(p["title"])}</h1></div></section>
<section class="section" style="padding-top:clamp(40px,5vw,64px)"><div class="wrap article-grid"><article class="prose">{hero_img}{html_}</article>{side}</div></section>
<section class="section section--sand"><div class="wrap">{sec_head("Читайте також", "Інші статті")}<div class="posts">{"".join(post_card(x) for x in related)}</div></div></section>'''
        st = p.get("seo_title") or p["title"]
        dup = sum(1 for x in POSTS if (x.get("seo_title") or x["title"]) == st) > 1
        ds = p["desc"] if p["desc"] and sum(1 for x in POSTS if x["desc"] == p["desc"]) == 1 else re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", p["html"])).strip()[:220]
        page(p["path"], p["title"] if dup else st, ds or p["title"], body, og=p["image"] or None, schema=[crumbs_schema(crumbs, p["path"]), {
            "@context": "https://schema.org", "@type": "Article", "headline": p["title"], "datePublished": d, "image": DOMAIN + p["image"] if p["image"] else None,
            "author": {"@type": "Organization", "name": "Yeremchuk Dental"}, "publisher": {"@type": "Organization", "name": "Yeremchuk Dental"}, "mainEntityOfPage": DOMAIN + p["path"]}])


# --------------------------------------------------------------------------- output

def rel(target, here):
    """Root-relative URL -> relative from page directory `here` (a URL path)."""
    if not target.startswith("/") or target.startswith("//"):
        return target
    frag = ""
    if "#" in target:
        target, frag = target.split("#", 1)
        frag = "#" + frag
    q = ""
    if "?" in target:
        target, q = target.split("?", 1)
        q = "?" + q
    base_dir = here if here.endswith("/") else here.rsplit("/", 1)[0] + "/"
    depth = base_dir.strip("/").count("/") + (1 if base_dir.strip("/") else 0)
    prefix = "../" * depth
    t = target.lstrip("/")
    out = (prefix + t) or "./"
    return out + q + frag


ATTR = re.compile(r'(\s(?:href|src|data-zoom|action|data-map-local)=")(/[^"]*)"')


def localize(doc, path):
    def sub(m):
        return f'{m.group(1)}{rel(m.group(2), path)}"'
    doc = ATTR.sub(sub, doc)
    pre = rel("/assets/", path)[: -len("assets/")]
    doc = doc.replace("&quot;/assets/", "&quot;" + pre + "assets/")
    # url(...) inside inline style attributes
    return doc


REDIRECTS = {"/chernivtsi/price-list-chernivtsi/": "/price-list-chernivtsi/", "/staff/lubinec-marina/": "/staff/lyubinecz-maryna-myhajlivna/",
             "/chernivtsi/service/likuvannya-zubiv/": "/services-chernivtsi/", "/chernivtsi/service/likuvannya-zubnyh-kanaliv/": "/services-chernivtsi/",
             "/chernivtsi/service/profesijna-gigiyena-rotovoyi-porozhnyny/": "/services-chernivtsi/"}
LINK_RE = re.compile(r'<a\s([^>]*?)href="(/[^"]*)"([^>]*)>(.*?)</a>', re.S)


def target_exists(u):
    p = u.split("#")[0].split("?")[0]
    if p in PAGES_OUT or p == "/":
        return True
    for base in (SRC, os.path.join(SRC, "static")):
        f = os.path.join(base, p.lstrip("/"))
        if os.path.isfile(f):
            return True
    return False


def fix_links(doc):
    doc = re.sub(r'<a [^>]*href="/cdn-cgi/l/email-protection[^"]*"[^>]*>.*?</a>', f'<a href="mailto:{EMAIL}">{EMAIL}</a>', doc, flags=re.S)
    def sub(m):
        u = m.group(2)
        if target_exists(u):
            return m.group(0)
        p = u.split("#")[0].split("?")[0]
        if p in REDIRECTS:
            return f'<a {m.group(1)}href="{REDIRECTS[p]}"{m.group(3)}>{m.group(4)}</a>'
        return m.group(4)  # unknown/obsolete target: keep the text, drop the link
    return LINK_RE.sub(sub, doc)


def write_all():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(OUT, "assets"))
    for f in os.listdir(os.path.join(SRC, "static")):
        shutil.copy(os.path.join(SRC, "static", f), os.path.join(OUT, f))
    for path, doc in PAGES_OUT.items():
        if path.endswith(".html"):
            fp = os.path.join(OUT, path.lstrip("/"))
            # 404 is served from any depth -> keep root-relative links but make them absolute to the site root
            out = fix_links(doc)
        else:
            fp = os.path.join(OUT, path.lstrip("/"), "index.html")
            out = localize(fix_links(doc), path)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(out)
    # sitemap & robots
    urls = [p for p in PAGES_OUT if not p.endswith(".html") and p != "/dyakuyu/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in sorted(urls):
        pr = "1.0" if u == "/" else ("0.9" if u.count("/") <= 3 and u.startswith("/service/") else "0.7")
        sm.append(f"<url><loc>{DOMAIN}{u}</loc><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm))
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /dyakuyu/\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print("pages:", len(PAGES_OUT))


def main():
    global BUILD_V
    import hashlib
    h = hashlib.md5()
    for sub in ("css/main.css", "js/main.js", "js/config.js"):
        h.update(open(os.path.join(SRC, "assets", sub), "rb").read())
    BUILD_V = h.hexdigest()[:8]
    build_home()
    build_services()
    build_services_cv()
    for slug in CAT_ORDER:
        build_category(slug)
    for path, rec in SVC.items():
        if path in PAGES_OUT:
            continue
        build_subservice(path, rec)
    build_prices("/price-list/", PRICES_IF, "Івано-Франківськ")
    build_prices("/price-list-chernivtsi/", PRICES_CV, "Чернівці")
    build_staff()
    build_reviews()
    build_faq()
    build_chapu()
    build_portfolio()
    build_gallery()
    build_about()
    build_specials()
    build_contacts()
    build_chernivtsi()
    build_misc()
    build_blog()
    write_all()


if __name__ == "__main__":
    main()
