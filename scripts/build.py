#!/usr/bin/env python3
"""Static site generator. Reads data/jobs.json + config.json, writes docs/ (GitHub Pages ready).

Usage: python3 scripts/build.py
"""
import html
import json
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
REQUIRED = ["id", "title", "organisation", "category", "posts", "qualification",
            "last_date", "apply_url", "official_site", "summary", "how_to_apply", "posted"]


def esc(s):
    return html.escape(str(s), quote=True)


def load():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    jobs = json.loads((ROOT / "data" / "jobs.json").read_text(encoding="utf-8"))
    return cfg, jobs


def validate(jobs):
    errors, seen = [], set()
    for j in jobs:
        jid = j.get("id", "<no id>")
        for k in REQUIRED:
            if not j.get(k):
                errors.append(f"{jid}: missing '{k}'")
        if j.get("id") in seen:
            errors.append(f"{jid}: duplicate id")
        seen.add(j.get("id"))
        if j.get("id") and not re.fullmatch(r"[a-z0-9-]+", j["id"]):
            errors.append(f"{jid}: id must be lowercase letters, digits and hyphens")
        for k in ("start_date", "last_date", "posted"):
            if j.get(k):
                try:
                    datetime.strptime(j[k], "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{jid}: '{k}' must be YYYY-MM-DD")
        if j.get("apply_url") and not j["apply_url"].startswith("https://"):
            errors.append(f"{jid}: apply_url must start with https://")
    return errors


def fmt_date(s):
    if not s:
        return "Not stated"
    d = datetime.strptime(s, "%Y-%m-%d")
    return f"{d.day} {d.strftime('%B %Y')}"


def days_left(j):
    return (datetime.strptime(j["last_date"], "%Y-%m-%d").date() - date.today()).days


def head(cfg, title, desc, path, extra=""):
    base = cfg["base_url"].rstrip("/")
    full = f"{title} | {cfg['name']}" if path != "" else f"{cfg['name']}: {cfg['tagline']}"
    ads = ""
    if cfg.get("ads_enabled") and cfg.get("adsense_client"):
        ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
               f'?client={esc(cfg["adsense_client"])}" crossorigin="anonymous"></script>')
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{base}/{path}">
<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta name="theme-color" content="#0f3d91">
<link rel="stylesheet" href="{'../' if path.startswith('jobs/') else ''}assets/style.css">
<link rel="alternate" type="application/rss+xml" title="{esc(cfg['name'])}" href="{base}/feed.xml">
{ads}{extra}
</head>"""


def header(cfg, depth):
    p = "../" * depth
    tg = ""
    if cfg.get("telegram_url"):
        tg = f'<a class="btn small" href="{esc(cfg["telegram_url"])}" rel="noopener">Get alerts on Telegram</a>'
    return f"""<body>
<header class="top"><div class="wrap bar">
<a class="brand" href="{p}index.html">{esc(cfg['name'])}</a>
<nav><a href="{p}index.html">Jobs</a><a href="{p}about.html">About</a><a href="{p}contact.html">Contact</a>{tg}</nav>
</div></header>"""


def footer(cfg, depth):
    p = "../" * depth
    return f"""<footer class="foot"><div class="wrap">
<p><strong>Always confirm on the official notice.</strong> We summarise public government notifications in our own words and link to the official source. We are not affiliated with any recruiting body.</p>
<p><a href="{p}about.html">About</a> · <a href="{p}privacy.html">Privacy</a> · <a href="{p}disclaimer.html">Disclaimer</a> · <a href="{p}contact.html">Contact</a> · <a href="{p}feed.xml">RSS</a></p>
<p>&copy; {date.today().year} {esc(cfg['name'])}</p>
</div></footer>"""


def ad_slot(cfg, label):
    if not (cfg.get("ads_enabled") and cfg.get("adsense_client")):
        return ""
    return (f'<div class="ad" aria-label="Advertisement"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{esc(cfg["adsense_client"])}" data-ad-format="auto" '
            f'data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>')


def card(j):
    left = days_left(j)
    return f"""<article class="card" data-search="{esc((j['title'] + ' ' + j['organisation'] + ' ' + j['posts'] + ' ' + ' '.join(j.get('branches', []))).lower())}" data-category="{esc(j['category'])}" data-branches="{esc('|'.join(j.get('branches', [])))}" data-last="{esc(j['last_date'])}">
<div class="meta"><span class="tag">{esc(j['category'])}</span><span class="badge" data-badge></span></div>
<h3><a href="jobs/{esc(j['id'])}.html">{esc(j['title'])}</a></h3>
<p class="org">{esc(j['organisation'])}</p>
<ul class="facts"><li><b>Posts:</b> {esc(j.get('vacancies') or j['posts'])}</li><li><b>Qualification:</b> {esc(j['qualification'])}</li><li><b>Last date:</b> {esc(fmt_date(j['last_date']))}</li></ul>
<a class="more" href="jobs/{esc(j['id'])}.html">Details and how to apply</a>
</article>"""


def build_index(cfg, jobs):
    cats = sorted({j["category"] for j in jobs})
    branches = sorted({b for j in jobs for b in j.get("branches", [])})
    cards = "\n".join(card(j) for j in sorted(jobs, key=lambda x: x["last_date"]))
    cat_opts = "".join(f'<option>{esc(c)}</option>' for c in cats)
    br_opts = "".join(f'<option>{esc(b)}</option>' for b in branches)
    page = head(cfg, cfg["name"], cfg["tagline"], "") + header(cfg, 0) + f"""
<main class="wrap">
<section class="hero"><h1>Government jobs for engineers</h1>
<p>{esc(cfg['tagline'])}. Sorted by closing date, so the urgent ones come first.</p></section>
<section class="filters" aria-label="Filters">
<input id="q" type="search" placeholder="Search by organisation, post or branch" aria-label="Search">
<select id="cat" aria-label="Category"><option value="">All categories</option>{cat_opts}</select>
<select id="br" aria-label="Branch"><option value="">All branches</option>{br_opts}</select>
<label class="chk"><input id="closed" type="checkbox"> Show closed</label>
</section>
<p id="count" class="count" aria-live="polite"></p>
<section id="list" class="grid">
{cards}
</section>
<p id="none" class="count" hidden>No openings match. Try clearing the filters.</p>
{ad_slot(cfg, 'list')}
</main>""" + footer(cfg, 0) + '<script src="assets/app.js"></script></body></html>'
    (OUT / "index.html").write_text(page, encoding="utf-8")


def build_job(cfg, j):
    base = cfg["base_url"].rstrip("/")
    steps = "".join(f"<li>{esc(s)}</li>" for s in j["how_to_apply"])
    branches = ", ".join(j.get("branches", [])) or "See notice"
    rows = [("Organisation", j["organisation"]), ("Post", j["posts"]),
            ("Vacancies", j.get("vacancies") or "See official notice"),
            ("Qualification", j["qualification"]), ("Branches", branches),
            ("Location", j.get("location") or "See official notice"),
            ("Application opens", fmt_date(j.get("start_date"))),
            ("Last date", fmt_date(j["last_date"]))]
    table = "".join(f"<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in rows)
    tips = f'<section class="tip"><h2>Our note</h2><p>{esc(j["tips"])}</p></section>' if j.get("tips") else ""
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": j["title"],
                     "datePublished": j["posted"], "author": {"@type": "Organization", "name": cfg["name"]},
                     "mainEntityOfPage": f"{base}/jobs/{j['id']}.html"})
    page = head(cfg, j["title"], j["summary"][:155], f"jobs/{j['id']}.html",
                f'<script type="application/ld+json">{ld}</script>') + header(cfg, 1) + f"""
<main class="wrap narrow">
<nav class="crumb"><a href="../index.html">Jobs</a> / {esc(j['category'])}</nav>
<h1>{esc(j['title'])}</h1>
<p class="status"><span class="badge" id="badge" data-last="{esc(j['last_date'])}"></span> Last date: <b>{esc(fmt_date(j['last_date']))}</b></p>
<p>{esc(j['summary'])}</p>
<a class="btn big" href="{esc(j['apply_url'])}" rel="noopener nofollow" target="_blank">Open the official site ({esc(j['official_site'])})</a>
{ad_slot(cfg, 'top')}
<h2>Key details</h2>
<table class="kv">{table}</table>
<h2>How to apply</h2>
<ol>{steps}</ol>
{tips}
<p class="warn">We link to the official website and do not take applications. Confirm every date, fee and eligibility rule in the official notice before you apply.{' Details on this page have not yet been checked line by line against the official PDF.' if not j.get('verified') else ''}</p>
<p class="small">Posted {esc(fmt_date(j['posted']))}. Spotted a mistake? <a href="../contact.html">Tell us</a>.</p>
{ad_slot(cfg, 'bottom')}
</main>""" + footer(cfg, 1) + '<script src="../assets/app.js"></script></body></html>'
    (OUT / "jobs" / f"{j['id']}.html").write_text(page, encoding="utf-8")


STATIC = {
    "about": ("About", "Who runs this site and how listings are made.", """
<h1>About {name}</h1>
<p>{name} lists government recruitment notices that suit engineers: PSU trainee posts, defence and space organisations, central and state engineering posts.</p>
<h2>How we work</h2>
<ul><li>We start from the official notification, not from other job websites.</li>
<li>We write each summary ourselves, in plain language, with the key dates and eligibility.</li>
<li>Every listing links to the official website so you apply there, never through us.</li>
<li>Expired listings are marked closed, and corrections are made when readers report them.</li></ul>
<h2>Who we are</h2>
<p>This site is run by a software engineer who got tired of cluttered job sites full of pop-ups. Questions or corrections: <a href="contact.html">contact us</a>.</p>"""),
    "privacy": ("Privacy Policy", "How this site handles data and cookies.", """
<h1>Privacy Policy</h1>
<p>Last updated: {today}</p>
<p>{name} does not ask you to create an account and does not collect personal information through forms.</p>
<h2>Cookies and advertising</h2>
<p>This site may show advertisements served by Google AdSense. Google and its partners may use cookies to show ads based on your visits to this and other websites. You can opt out of personalised advertising in your Google Ads settings at adssettings.google.com.</p>
<h2>Analytics</h2>
<p>We may use privacy-friendly analytics to count visits and see which pages are useful. This data is aggregated and does not identify you.</p>
<h2>External links</h2>
<p>Listings link to official government websites. We are not responsible for the content or privacy practices of those sites.</p>
<h2>Contact</h2>
<p>For privacy questions, write to <a href="mailto:{email}">{email}</a>.</p>"""),
    "disclaimer": ("Disclaimer", "Terms of use and accuracy notice.", """
<h1>Disclaimer</h1>
<p>{name} is an independent information website. We are not a government body and are not affiliated with any recruiting organisation listed here.</p>
<p>We work to keep listings accurate, but dates, vacancies, fees and eligibility can change or be extended. <strong>Always read the official notification and apply only through the official website.</strong> We do not charge fees, take applications, or guarantee any job. Be careful of anyone who asks for money to get you a government job.</p>
<p>We are not liable for any loss caused by using the information on this site.</p>"""),
    "contact": ("Contact", "Report a mistake or get in touch.", """
<h1>Contact</h1>
<p>Found an error, a missing notification, or a dead link? Email <a href="mailto:{email}">{email}</a> with the page address and what needs fixing. We aim to correct confirmed mistakes quickly.</p>"""),
}


def build_static(cfg):
    for slug, (title, desc, body) in STATIC.items():
        body = body.format(name=esc(cfg["name"]), email=esc(cfg["contact_email"]), today=date.today().strftime("%d %B %Y"))
        page = head(cfg, title, desc, f"{slug}.html") + header(cfg, 0) + f'<main class="wrap narrow">{body}</main>' + footer(cfg, 0) + "</body></html>"
        (OUT / f"{slug}.html").write_text(page, encoding="utf-8")


def build_feeds(cfg, jobs):
    base = cfg["base_url"].rstrip("/")
    urls = [f"{base}/", f"{base}/about.html", f"{base}/contact.html", f"{base}/privacy.html", f"{base}/disclaimer.html"]
    urls += [f"{base}/jobs/{j['id']}.html" for j in jobs]
    sm = "".join(f"<url><loc>{esc(u)}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")
    items = "".join(
        f"<item><title>{esc(j['title'])}</title><link>{base}/jobs/{j['id']}.html</link>"
        f"<guid>{base}/jobs/{j['id']}.html</guid><description>{esc(j['summary'])}</description></item>"
        for j in sorted(jobs, key=lambda x: x["posted"], reverse=True))
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(cfg["name"])}</title>'
        f'<link>{base}/</link><description>{esc(cfg["tagline"])}</description>{items}</channel></rss>', encoding="utf-8")


def mirror_to_root():
    """Copy the built site to the repo root too, so GitHub Pages works whether
    the source is set to /docs or to (root)."""
    for name in ["index.html", "about.html", "privacy.html", "disclaimer.html", "contact.html",
                 "feed.xml", "sitemap.xml", "robots.txt", ".nojekyll"]:
        shutil.copy2(OUT / name, ROOT / name)
    if (ROOT / "jobs").exists():
        shutil.rmtree(ROOT / "jobs")
    shutil.copytree(OUT / "jobs", ROOT / "jobs")


def main():
    cfg, jobs = load()
    errors = validate(jobs)
    if errors:
        print("Fix these before building:\n - " + "\n - ".join(errors))
        sys.exit(1)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "jobs").mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    build_index(cfg, jobs)
    for j in jobs:
        build_job(cfg, j)
    build_static(cfg)
    build_feeds(cfg, jobs)
    mirror_to_root()
    print(f"Built {len(jobs)} listings into {OUT}")


if __name__ == "__main__":
    main()
