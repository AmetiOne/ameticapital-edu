#!/usr/bin/env python3
"""ameticapital.com: offline checks over the published pages.

No network, no installs. Run from the repo root:  python3 checks/verify.py
"""
import html, json, os, re, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ameticapital.com"
GA = "G-69XSR9GTZT"
fails = []


def check(name, bad):
    print(("PASS  " if not bad else "FAIL  ") + name + (f": {bad}" if bad else ""))
    if bad:
        fails.append(name)


files = sorted(os.path.relpath(os.path.join(d, f), B) for d, _, fs in os.walk(B) for f in fs
               if not re.search(r"/(\.git|checks|functions)(/|$)", d + "/"))
pages = {f: open(os.path.join(B, f), encoding="utf-8").read() for f in files if f.endswith(".html")}
route = lambda f: "/" + (re.sub(r"index\.html$", "", f) if f.endswith("index.html") else f[:-5])
live = {f: h for f, h in pages.items() if f != "404.html"}
routes = {route(f) for f in live}
val = lambda rx, h: html.unescape((re.search(rx, h, re.S) or [None, ""])[1])
title = {f: val(r"<title>(.*?)</title>", h) for f, h in live.items()}
desc = {f: val(r'<meta\s+name="description"\s+content="([^"]*)"', h) for f, h in live.items()}
check("titles: unique, 60 characters or fewer", [f for f in live if not 0 < len(title[f]) <= 60] + (["duplicate"] if len(set(title.values())) < len(live) else []))
check("descriptions: unique, 70 to 160 characters", [f for f in live if not 70 <= len(desc[f]) <= 160] + (["duplicate"] if len(set(desc.values())) < len(live) else []))
check("one h1 per page", [f for f, h in pages.items() if len(re.findall(r"<h1[ >]", h)) != 1])
check("canonical is the page's own address", [f for f, h in live.items() if val(r'rel="canonical" href="([^"]*)"', h) != SITE + route(f)])
sm = re.findall(r"<loc>(.*?)</loc>", open(os.path.join(B, "sitemap.xml")).read())
check("sitemap lists every page once", sorted(set(sm) ^ {SITE + r for r in routes}) + (["duplicate"] if len(sm) != len(set(sm)) else []))
bad = []
for f, h in pages.items():
    for u in re.findall(r'(?:href|src)="(/[^"#?]*)', h):
        if not (u in routes or u.lstrip("/") in files or u.startswith("/cdn-cgi/")):
            bad.append(f"{f} -> {u}")
    ids = set(re.findall(r'\sid="([^"]+)"', h))
    bad += [f"{f} -> #{a}" for a in re.findall(r'href="#([^"]+)"', h) if a not in ids]
check("internal links and page anchors resolve", bad)
bad = []
for f, h in pages.items():
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            json.loads(s)
        except ValueError as e:
            bad.append(f"{f}: {e}")
check("structured data parses", bad)
check("no broken table cells, review notes or placeholder text", [f for f, h in pages.items() if re.search(r'>class="|lorem|TODO|Subscribe', h)])
check(f"Google Analytics {GA}: one loader on every page but privacy, none on 404", [f for f, h in live.items() if f != "privacy/index.html" and h.count("gtag/js?id=" + GA) != 1] + (["404.html"] if GA in pages["404.html"] else []))
legal = {"about/index.html", "contact/index.html", "privacy/index.html", "terms/index.html"}
check("ad script on editorial pages only (as /about/ says)", [f for f, h in live.items() if (h.count("adsbygoogle.js") == 1) == (f in legal)])
hdr = open(os.path.join(B, "_headers")).read()
check("_headers: preview hosts stay out of search; policy does not block the ad script", [] if "X-Robots-Tag: noindex" in hdr and "script-src" not in hdr and "default-src" not in hdr and "frame-ancestors 'none'" in hdr else ["_headers"])
js = open(os.path.join(B, "tools.js")).read()
check("calculators send nothing", [w for w in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage") if w in js])
check("no form posts anywhere", [f for f, h in pages.items() if re.search(r"<form[^>]*\saction=", h)])
tools = set(re.findall(r'case .([a-z-]+).:', js))
check("every calculator form has its code", sorted({t for h in pages.values() for t in re.findall(r'data-tool="([a-z-]+)"', h)} ^ tools))
print(f"\n{len(pages)} pages, {len(files)} files. " + ("All checks passed." if not fails else f"{len(fails)} FAILED."))
sys.exit(1 if fails else 0)
