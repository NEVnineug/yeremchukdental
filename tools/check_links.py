#!/usr/bin/env python3
"""Checks that every internal href/src in docs/ resolves to a file."""
import os, re, sys, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
ROOT = os.path.abspath(ROOT)
bad, n = {}, 0
ids_cache = {}
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.endswith(".html"):
            continue
        fp = os.path.join(dp, f)
        doc = open(fp, encoding="utf-8").read()
        for attr, u in re.findall(r'\s(href|src|data-zoom)="([^"]*)"', doc):
            if re.match(r"^(https?:|mailto:|tel:|viber:|data:|#|javascript:)", u) or u == "":
                continue
            n += 1
            if f == "404.html":
                continue
            path = urllib.parse.unquote(u.split("#")[0].split("?")[0])
            tgt = os.path.normpath(os.path.join(dp, path))
            if os.path.isdir(tgt):
                tgt = os.path.join(tgt, "index.html")
            if not os.path.exists(tgt):
                bad.setdefault(u, []).append(os.path.relpath(fp, ROOT))
print("checked", n, "links; broken:", len(bad))
for u, where in sorted(bad.items())[:80]:
    print(" ", u, "<-", where[:3], len(where))
sys.exit(1 if bad else 0)
