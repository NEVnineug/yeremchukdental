"""Extract structured content from a local mirror of the original yeremchukdental.ua.

Usage:  python3 tools/extract.py <mirror_dir>
  <mirror_dir>/pages/*.html   – pages from the sitemaps (path '/' -> '__')
  <mirror_dir>/revp/p*.html   – paginated /reviews/page/N/

Writes src/content/*.json and src/content/images.json (list of remote images to fetch).
Only facts present on the original site end up in the JSON.
"""
import json
import os
import re
import sys
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

MIRROR = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "src", "content")
os.makedirs(OUT, exist_ok=True)
HOST = "https://yeremchukdental.ua"
IMAGES = {}  # remote url -> local name


def norm(t):
    return re.sub(r"\s+", " ", t or "").strip()


def load(name):
    p = os.path.join(MIRROR, "pages", name + ".html")
    if not os.path.exists(p):
        return None
    s = BeautifulSoup(open(p, encoding="utf-8", errors="ignore").read(), "lxml")
    for c in s.find_all(string=lambda x: isinstance(x, Comment)):
        c.extract()
    return s


def meta(s):
    title = norm(s.title.get_text()) if s.title else ""
    d = s.find("meta", attrs={"name": "description"})
    og = s.find("meta", property="og:image")
    pub = s.find("meta", property="article:published_time")
    return {
        "title": title,
        "desc": norm(d.get("content")) if d else "",
        "og": og.get("content") if og else "",
        "date": pub.get("content")[:10] if pub else "",
    }


def img_src(el):
    return el.get("data-lazy-src") or el.get("data-src") or el.get("src") or ""


def local_img(url, kind="content"):
    """Register a remote image and return its local asset path."""
    if not url:
        return ""
    url = url.split("?")[0]
    if url.startswith("/"):
        url = HOST + url
    if "yeremchukdental.ua" not in url:
        return ""
    if url in IMAGES:
        return "/assets/img/" + IMAGES[url]
    base = os.path.basename(urlparse(url).path)
    stem = re.sub(r"[^a-z0-9\-]+", "-", os.path.splitext(base)[0].lower()).strip("-")[:70]
    name = f"{kind}/{stem}.webp"
    # avoid collisions
    while name in IMAGES.values() and IMAGES.get(url) != name:
        stem += "-x"
        name = f"{kind}/{stem}.webp"
    IMAGES[url] = name
    return "/assets/img/" + name


def internal(href):
    """Turn an absolute site link into a root-relative path."""
    if not href:
        return href
    href = href.strip()
    if href.startswith(HOST):
        href = href[len(HOST):] or "/"
    if href.startswith("//yeremchukdental.ua"):
        href = href[len("//yeremchukdental.ua"):] or "/"
    return href


BOILER = re.compile(
    r"(Тичини|Довга, ?98|\(067\)-455|Запишіться на прийом онлайн|Заповніть, будь ласка, форму|wbcr_snippet|"
    r"Номер телефону не буде|Я погоджуюсь з обробкою)",
    re.I,
)

ALLOWED = {"h2", "h3", "h4", "p", "ul", "ol", "li", "strong", "b", "em", "i", "a", "table", "thead",
           "tbody", "tr", "th", "td", "blockquote", "br", "img", "figure", "figcaption"}


def clean_html(root, drop_first_h1=True, img_kind="content"):
    """Sanitise an article container into minimal semantic HTML."""
    root = BeautifulSoup(str(root), "lxml")
    for t in root(["script", "style", "noscript", "svg", "form", "button", "iframe", "input", "select",
                   "textarea", "nav"]):
        t.decompose()
    for h in root.find_all(["h1"]):
        h.decompose()
    for h in root.find_all(["h5", "h6"]):
        h.name = "h4"
    out = []

    def render(node):
        if isinstance(node, NavigableString):
            return str(node).replace("<", "&lt;").replace(">", "&gt;")
        if not isinstance(node, Tag):
            return ""
        inner = "".join(render(c) for c in node.children)
        n = node.name
        if n == "img":
            src = local_img(img_src(node), img_kind)
            if not src:
                return ""
            alt = norm(node.get("alt", "")).replace('"', "&quot;")
            return f'<img src="{src}" alt="{alt}" loading="lazy">'
        if n not in ALLOWED:
            return inner
        if n == "a":
            href = internal(node.get("href", ""))
            if not href or href.startswith("#") or "javascript" in href:
                return inner
            ext = not href.startswith("/")
            rel = ' target="_blank" rel="noopener"' if ext else ""
            return f'<a href="{href}"{rel}>{inner}</a>'
        if n in ("b",):
            n = "strong"
        if n in ("i",):
            n = "em"
        if n == "br":
            return "<br>"
        if n in ("p", "li", "h2", "h3", "h4", "td", "th") and not norm(re.sub("<[^>]+>", "", inner)) and "<img" not in inner:
            return ""
        return f"<{n}>{inner}</{n}>"

    body = root.body or root
    html = "".join(render(c) for c in body.children)
    html = re.sub(r"\s+", " ", html)
    html = re.sub(r"(<br>\s*){2,}", "<br>", html)
    html = re.sub(r"<p>\s*(<br>)?\s*</p>", "", html)
    # drop boilerplate paragraphs
    parts = re.split(r"(?=<(?:p|h2|h3|h4|ul|ol|table)>)", html)
    keep = [p for p in parts if not BOILER.search(p)]
    html = "".join(keep).strip()
    # unwrap stray spans already removed; remove nested strong in headings
    html = re.sub(r"<(h[234])><strong>(.*?)</strong></\1>", r"<\1>\2</\1>", html)
    html = html.replace("Yeremchuk  Dental", "Yeremchuk Dental").replace("RoyalDental", "Yeremchuk Dental")
    return html


# ---------------------------------------------------------------- prices

def prices(name):
    s = load(name)
    cats = []
    for b in s.select(".price-category-block"):
        cat = norm(b.select_one(".category").get_text())
        items = []
        for r in b.select(".price-row"):
            items.append({"name": norm(r.select_one(".name").get_text()),
                          "price": norm(r.select_one(".price").get_text())})
        cats.append({"cat": cat, "items": items})
    return cats


# ---------------------------------------------------------------- services tree

def service_tree(name):
    s = load(name)
    cats = []
    for it in s.select(".service-item"):
        a = it.select_one(".title a")
        icon = it.select_one(".title img")
        kids = [{"name": norm(x.get_text()), "path": internal(x["href"])} for x in it.select(".children-list a")]
        cats.append({"name": norm(a.get_text()), "path": internal(a["href"]),
                     "icon_alt": icon.get("alt", "") if icon else "", "children": kids})
    # single links (e.g. consultations) outside .service-item
    singles = []
    wrap = s.select_one(".services-wrapper")
    if wrap:
        for a in wrap.select("a"):
            if a.find_parent(class_="service-item"):
                continue
            singles.append({"name": norm(a.get_text()), "path": internal(a["href"])})
    return {"categories": cats, "singles": singles}


# ---------------------------------------------------------------- service pages

SKIP_SECTION_IDS = {"kak-naiti", "carta", "fahivci", "otziv", "section-2", "bloc-diznat"}
SKIP_HEADINGS = re.compile(r"(Як нас знайти|Інші послуги|Запишіться на|Наші фахівці|Залиште Вашу заявку|"
                           r"Розрахуйте вартість|Одна ціна на сайті|Лікування в розстрочку|Таблиця з цінами|"
                           r"Ціни зубних|Ціни на|ціни на)", re.I)
FILTER_ITEM = re.compile(r"(Більше 1500|ЗАПИСАТИСЬ|ЗАЛИШИТИ|РОЗРАХУВАТИ|Більше відгуків)", re.I)


def widget_type(w):
    for c in w.get("class", []):
        if c.startswith("elementor-widget-") and c != "elementor-widget":
            return c[len("elementor-widget-"):]
    return ""


def elementor_blocks(s):
    """Turn elementor sections into generic content blocks."""
    el = s.select_one("#page > div.elementor")
    blocks, testimonials, hero = [], [], []
    if not el:
        return blocks, testimonials, hero
    secs = el.select("section.elementor-top-section")
    for i, sec in enumerate(secs):
        sid = sec.get("id") or ""
        widgets = [w for w in sec.select(".elementor-widget") if not w.find_parent(class_="elementor-widget")]
        if not widgets:
            continue
        if i == 0:
            # hero: h-heading + image boxes = key benefits
            for w in widgets:
                if widget_type(w) == "image-box":
                    t = norm(w.get_text(" "))
                    if t and not FILTER_ITEM.search(t):
                        hero.append(t)
                elif widget_type(w) == "heading" and SKIP_HEADINGS.search(norm(w.get_text(" "))):
                    break
            continue
        if sid in SKIP_SECTION_IDS or sid == "rossrochca":
            continue
        if sid == "pochemu" and any(norm(w.get_text(" ")) in ("Видалення зубів", "Вініри") for w in widgets):
            continue  # "other services" links grid
        # testimonials
        tc = sec.select(".elementor-testimonial")
        if tc or any(widget_type(w) == "testimonial-carousel" for w in widgets):
            for t in sec.select(".swiper-slide"):
                txt = t.select_one(".elementor-testimonial__text")
                nm = t.select_one(".elementor-testimonial__name")
                ttl = t.select_one(".elementor-testimonial__title")
                if txt and nm:
                    testimonials.append({"name": norm(nm.get_text()), "date": norm(ttl.get_text()) if ttl else "",
                                         "text": norm(txt.get_text(" "))})
            continue
        title, items, article = "", [], []
        for w in widgets:
            typ = widget_type(w)
            t = norm(w.get_text(" "))
            if not t or BOILER.search(t) or FILTER_ITEM.search(t):
                continue
            if typ == "heading":
                if SKIP_HEADINGS.search(t):
                    title = "__skip__"
                    break
                if not title:
                    title = t
                else:
                    items.append({"title": t, "text": ""})
            elif typ in ("image-box", "icon-box"):
                ti = w.select_one(".elementor-image-box-title, .elementor-icon-box-title")
                de = w.select_one(".elementor-image-box-description, .elementor-icon-box-description")
                items.append({"title": norm(ti.get_text(" ")) if ti else t,
                              "text": norm(de.get_text(" ")) if de else ""})
            elif typ in ("text-editor", "theme-post-content"):
                html = clean_html(w, img_kind="services")
                if w.find(["h2", "h3"]) or len(t) > 600:
                    article.append(html)
                elif items and not items[-1]["text"]:
                    items[-1]["text"] = t
                else:
                    items.append({"title": "", "text": t})
        if title == "__skip__":
            continue
        # merge "heading pairs" (title + text in consecutive headings)
        if items and all(not x["text"] for x in items) and len(items) % 2 == 0 and len(items) >= 4 and \
                all(len(items[k]["title"]) > len(items[k - 1]["title"]) for k in range(1, len(items), 2)):
            items = [{"title": items[k]["title"], "text": items[k + 1]["title"]} for k in range(0, len(items), 2)]
        if article:
            blocks.append({"type": "article", "title": title, "html": "".join(article)})
        elif items or title:
            if title and not items and len(title) < 60:
                continue
            blocks.append({"type": "features", "title": title, "items": items})
    return blocks, testimonials, hero


def page_record(path, s):
    m = meta(s)
    h1 = s.find("h1")
    rec = {"path": path, "title": m["title"], "desc": m["desc"], "h1": norm(h1.get_text()) if h1 else "",
           "og": local_img(m["og"], "og") if m["og"] else ""}
    crumbs = s.select(".breadcrumbs-wrapper a, .breadcrumbs a")
    rec["crumbs"] = [{"name": norm(a.get_text()), "path": internal(a.get("href"))} for a in crumbs]
    return rec


def service_page(fname, path):
    s = load(fname)
    if s is None:
        return None
    for t in s(["script", "style", "noscript", "svg"]):
        t.decompose()
    rec = page_record(path, s)
    text = s.select_one("#page > div.text .content-container") or s.select_one("#page > div.text")
    if text is not None:
        rec["html"] = clean_html(text, img_kind="services")
        rec["blocks"], rec["testimonials"], rec["hero"] = [], [], []
    else:
        rec["html"] = ""
        rec["blocks"], rec["testimonials"], rec["hero"] = elementor_blocks(s)
        hh = s.select_one("#page > div.elementor h1, #page > div.elementor .elementor-heading-title")
        if not rec["h1"] and hh:
            rec["h1"] = norm(hh.get_text())
    return rec


# ---------------------------------------------------------------- run

def main():
    data = {}
    data["prices_if"] = prices("price-list")
    data["prices_cv"] = prices("price-list-chernivtsi")
    data["services_if"] = service_tree("services")
    data["services_cv"] = service_tree("services-chernivtsi")

    # service pages
    svc = {}
    for fn in sorted(os.listdir(os.path.join(MIRROR, "pages"))):
        if not fn.endswith(".html"):
            continue
        stem = fn[:-5]
        if stem.startswith("service__") or stem.startswith("chernivtsi__service__"):
            path = "/" + stem.replace("__", "/") + "/"
            r = service_page(stem, path)
            if r:
                svc[path] = r
    data["service_pages"] = svc

    # staff
    s = load("staff")
    staff = []
    for it in s.select(".staff-item"):
        a = it.select_one("a")
        slug = internal(a["href"]).strip("/").split("/")[-1]
        nm = it.select_one(".name")
        staff.append({"slug": slug, "name": norm(nm.get_text()), "role": norm(it.select_one(".description").get_text()),
                      "photo": local_img(img_src(it.select_one("img.staff-img")), "staff")})
    for d in staff:
        p = load("staff__" + d["slug"])
        if p is None:
            continue
        for t in p(["script", "style", "noscript", "svg"]):
            t.decompose()
        box = None
        for c in p.select("#page > div.container > .content-container"):
            if "Запишіться на прийом" not in c.get_text():
                box = c
                break
        spec = p.select_one("#page .inner-wrapper h2")
        d["spec"] = norm(spec.get_text()) if spec else ""
        certs = []
        if box:
            for im in box.find_all("img"):
                src = img_src(im)
                if "/uploads/" in src and src != "" and not src.endswith(".png"):
                    full = re.sub(r"-\d+x\d+(\.\w+)$", r"\1", src)
                    certs.append(local_img(full, "certs"))
                im.decompose()
            d["html"] = clean_html(box)
        d["certs"] = certs
        d["title"] = meta(p)["title"]
        d["desc"] = meta(p)["desc"]
    data["staff"] = staff

    # reviews
    reviews = []
    seen = set()
    for i in range(1, 11):
        p = os.path.join(MIRROR, "revp", f"p{i}.html")
        if not os.path.exists(p):
            continue
        rs = BeautifulSoup(open(p, encoding="utf-8").read(), "lxml")
        for it in rs.select(".text-review-item"):
            nm = norm(it.select_one(".name").get_text()) if it.select_one(".name") else ""
            dt = norm(it.select_one(".date-review").get_text()) if it.select_one(".date-review") else ""
            tx = norm(it.select_one(".review-item-text").get_text(" ")) if it.select_one(".review-item-text") else ""
            stars = len(it.select(".review-rating .fa-star"))
            key = (nm, tx[:60])
            if tx and key not in seen:
                seen.add(key)
                reviews.append({"name": nm, "date": dt, "rating": stars or 5, "text": tx})
    data["reviews"] = reviews

    # faq
    s = load("faq")
    faq = []
    for it in s.select(".question-item"):
        q = it.select_one(".question")
        name = q.select_one(".name")
        nm = norm(name.get_text()) if name else ""
        if name:
            name.extract()
        faq.append({"q": norm(q.get_text(" ")), "name": nm,
                    "date": norm(it.select_one(".date").get_text()) if it.select_one(".date") else "",
                    "a": clean_html(it.select_one(".answer"))})
    data["faq"] = faq

    # chapu (video answers)
    s = load("chapu")
    raw = str(s)
    vids = re.findall(r"youtube_url&quot;:&quot;(https:\\/\\/youtu\.be\\/[A-Za-z0-9_-]{11})", raw)
    vids = [v.replace("\\/", "/").split("/")[-1] for v in vids]
    chapu_text = [norm(x.get_text(" ")) for x in s.select(".elementor-widget-heading, .elementor-widget-text-editor")]
    data["chapu"] = {"videos": vids, "text": [t for t in chapu_text if t]}

    # portfolio
    s = load("portfolio")
    pf = []
    for it in s.select(".portfolio-item"):
        im = it.select_one("img")
        bg = it.select_one("[data-bg]")
        pf.append({"title": norm(it.select_one(".title").get_text()),
                   "direction": norm(it.select_one(".description").get_text()).replace("Направлення:", "").strip(),
                   "after": local_img(img_src(im), "portfolio"),
                   "before": local_img(bg.get("data-bg"), "portfolio") if bg else ""})
    data["portfolio"] = pf

    # gallery
    s = load("galereya")
    gal = []
    for im in s.select("#page img"):
        src = img_src(im)
        if "/uploads/" in src and "shirt1" not in src and "859" not in src:
            gal.append({"src": local_img(src, "gallery"), "alt": norm(im.get("alt", ""))})
    data["gallery"] = gal

    # posts
    posts = []
    for fn in open(os.path.join(MIRROR, "sm_post.txt")).read().split():
        slug = fn.rstrip("/").split("/")[-1]
        p = load(slug)
        if p is None:
            continue
        m = meta(p)
        for t in p(["script", "style", "noscript", "svg"]):
            t.decompose()
        box = p.select_one("#page > div.text .content-container") or p.select_one("#page > div.text")
        h1 = p.find("h1")
        # remove the table of contents widget
        if box:
            for toc in box.select(".ez-toc-container, #ez-toc-container, .lwptoc, .toc"):
                toc.decompose()
        html = clean_html(box, img_kind="blog") if box else ""
        html = re.sub(r"^\s*☰\s*", "", html)
        posts.append({"slug": slug, "path": f"/{slug}/", "title": norm(h1.get_text()) if h1 else m["title"],
                      "seo_title": m["title"], "desc": m["desc"], "date": m["date"],
                      "image": local_img(m["og"], "blog") if m["og"] else "", "html": html})
    posts.sort(key=lambda x: x["date"], reverse=True)
    data["posts"] = posts

    # simple pages: keep cleaned html for reference rendering
    simple = {}
    for stem, path in [("pro-nas", "/pro-nas/"), ("stomatologichniy-turyzm", "/stomatologichniy-turyzm/"),
                       ("vakansiyi", "/vakansiyi/"), ("online", "/online/"), ("privacy-policy", "/privacy-policy/"),
                       ("chernivtsi", "/chernivtsi/"), ("specials__zsu20", "/specials/zsu20/"),
                       ("contacts", "/contacts/"), ("chernivtsi__kontakty-chernivczi", "/chernivtsi/kontakty-chernivczi/")]:
        p = load(stem)
        m = meta(p)
        for t in p(["script", "style", "noscript", "svg"]):
            t.decompose()
        box = p.select_one("#page > div.text .content-container") or p.select_one("#page > div.text") or \
            p.select_one("#page > div.elementor") or p.select_one("#page main")
        simple[path] = {"path": path, "title": m["title"], "desc": m["desc"],
                        "html": clean_html(box) if box else ""}
    data["pages"] = simple

    for k, v in data.items():
        json.dump(v, open(os.path.join(OUT, k + ".json"), "w"), ensure_ascii=False, indent=1)
    json.dump(IMAGES, open(os.path.join(OUT, "images.json"), "w"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in data.items()}, "images:", len(IMAGES))


if __name__ == "__main__":
    main()
