"""Download images referenced by src/content/images.json and store optimised WebP copies.

Usage: python3 tools/fetch_images.py <cache_dir>
"""
import hashlib
import io
import json
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = sys.argv[1]
os.makedirs(CACHE, exist_ok=True)
DEST = os.path.join(ROOT, "src", "assets", "img")
MAXW = {"staff": 800, "gallery": 1600, "portfolio": 900, "blog": 1200, "services": 1000, "certs": 900,
        "og": 1200, "content": 1000, "brand": 2000}

# extra hand-picked brand images: remote path -> local name
EXTRA = {
    "https://yeremchukdental.ua/wp-content/uploads/2023/11/859.png": "brand/hero-treatment.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2024/07/836-kopyya.png": "brand/reception-award.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2021/03/about_us_bg.jpg": "brand/team.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2024/07/00098.webp": "brand/award-certificate.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2023/11/media.jpg": "brand/founder-interview.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2022/07/review.png": "brand/video-review.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2021/03/about_us_bg_2.jpg": "brand/clinic-corridor.webp",
    "https://yeremchukdental.ua/wp-content/uploads/2022/07/screensh3434ot-at-jul-25-22-20-31.jpg": "brand/special-zsu.webp",
}


def fetch(url):
    key = hashlib.md5(url.encode()).hexdigest()
    p = os.path.join(CACHE, key)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "60", "-o", p, url], check=False)
    return p


def main():
    imgs = json.load(open(os.path.join(ROOT, "src", "content", "images.json")))
    imgs.update(EXTRA)
    failed, sizes = [], {}
    for url, name in imgs.items():
        out = os.path.join(DEST, name)
        if os.path.exists(out):
            continue
        p = fetch(url)
        try:
            im = Image.open(p)
            im.load()
        except Exception:
            failed.append(url)
            continue
        kind = name.split("/")[0]
        mw = MAXW.get(kind, 1200)
        if im.mode in ("P", "LA"):
            im = im.convert("RGBA")
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        if im.width > mw:
            im = im.resize((mw, round(im.height * mw / im.width)), Image.LANCZOS)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out, "WEBP", quality=80, method=6)
        sizes[name] = im.size
    meta_p = os.path.join(ROOT, "src", "content", "image_sizes.json")
    allsizes = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    allsizes.update({k: list(v) for k, v in sizes.items()})
    for name in imgs.values():
        out = os.path.join(DEST, name)
        if name not in allsizes and os.path.exists(out):
            allsizes[name] = list(Image.open(out).size)
    json.dump(allsizes, open(meta_p, "w"), indent=0)
    json.dump(failed, open(os.path.join(ROOT, "src", "content", "images_failed.json"), "w"), indent=1)
    print("done", len(imgs), "failed", len(failed))


if __name__ == "__main__":
    main()
