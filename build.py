#!/usr/bin/env python3
"""Builds the static site into public/ from site.json and the old Blogger posts.

    python3 build.py

No dependencies. Vercel serves public/ as-is (vercel.json: no build step), so run this
and commit public/ after every content change. Copy rules (Zipply DESIGN.md): Geist, ink
#0a0a0a, red #cc1d2a, red uppercase eyebrows, no italics, no em dashes, no exclamation marks.
"""
import html, json, re, pathlib

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"
S = json.loads((ROOT / "site.json").read_text())
E = html.escape

CSS = """
:root{--ink:#0a0a0a;--red:#cc1d2a;--muted:#6b6b6b;--line:#e8e8e8;--bg:#ffffff;--soft:#f7f7f7}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--ink);font-family:Geist,system-ui,-apple-system,sans-serif;font-size:17px;line-height:1.65;-webkit-font-smoothing:antialiased}
em,i{font-style:normal;font-weight:600}
a{color:var(--ink);text-decoration:underline;text-decoration-color:#cfcfcf;text-underline-offset:3px}
a:hover{text-decoration-color:var(--red);color:var(--red)}
.wrap{max-width:680px;margin:0 auto;padding:0 20px}
header.top{border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;height:64px}
.brand{font-weight:800;letter-spacing:-.02em;text-decoration:none}
.brand span{color:var(--red)}
nav a{margin-left:18px;font-size:15px;text-decoration:none;color:var(--muted)}
nav a:hover,nav a.on{color:var(--ink)}
nav a.on{font-weight:600}
main{padding:56px 0 72px}
.eyebrow{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.22em;color:var(--red);margin-bottom:10px}
h1{font-size:44px;line-height:1.05;font-weight:900;letter-spacing:-.04em;margin-bottom:18px}
h2{font-size:26px;line-height:1.2;font-weight:800;letter-spacing:-.025em;margin-bottom:14px}
h3{font-size:19px;font-weight:700;letter-spacing:-.02em;margin-bottom:4px}
p{margin-bottom:14px}
section{margin-top:56px}
.hero{display:flex;gap:28px;align-items:center}
.hero img{width:132px;height:132px;border-radius:999px;object-fit:cover;object-position:50% 25%;flex:none;border:3px solid #fff;box-shadow:0 0 0 1px var(--line)}
.lead{font-size:20px;color:#262626}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:8px 0 12px}
.stat{background:var(--red);color:#fff;border-radius:16px;padding:18px 18px 16px}
.stat b{display:block;font-size:34px;font-weight:800;letter-spacing:-.03em;line-height:1.1}
.stat span{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.12em;opacity:.92}
.small{font-size:14px;color:var(--muted)}
.card{border:1px solid var(--line);border-radius:16px;padding:20px 22px;margin-bottom:12px}
.card p{margin:6px 0 0;color:#333}
.pill{display:inline-block;background:var(--red);color:#fff;border-radius:999px;padding:11px 22px;font-weight:600;text-decoration:none;margin:4px 8px 4px 0}
.pill:hover{color:#fff;background:#a3151f}
.pill.ghost{background:#fff;color:var(--ink);border:1px solid var(--line)}
.pill.ghost:hover{border-color:var(--red);color:var(--red)}
ul.plain{list-style:none}
ul.plain li{padding:14px 0;border-bottom:1px solid var(--line)}
ul.plain li:last-child{border-bottom:0}
.tag{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.14em;color:var(--red);margin-left:8px}
.tag.done{color:var(--muted)}
.date{font-size:13px;color:var(--muted);font-weight:600}
article.post{font-size:18px}
article.post p{margin-bottom:18px}
article.post h1{font-size:38px}
footer{border-top:1px solid var(--line);padding:28px 0 40px;font-size:14px;color:var(--muted)}
footer a{color:var(--muted)}
@media(max-width:560px){h1{font-size:34px}.hero{flex-direction:column;align-items:flex-start;gap:18px}.hero img{width:96px;height:96px}nav a{margin-left:12px;font-size:14px}.stat b{font-size:28px}}
"""

NAV = [("/", "Home"), ("/now/", "Now"), ("/reading/", "Reading"), ("/writing/", "Writing"), ("/#contact", "Contact")]


def page(title, body, active="", desc=""):
    desc = desc or S["tagline"]
    nav = "".join(f'<a href="{h}"{" class=on" if h == active else ""}>{E(t)}</a>' for h, t in NAV)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{S['url']}/img/abhi.jpg"><meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">Abhimanyu Dwivedi<span>.</span></a><nav>{nav}</nav></div></header>
<main><div class="wrap">{body}</div></main>
<footer><div class="wrap">Abhimanyu Dwivedi. Building <a href="https://tryzipply.com">Zipply</a> in public from Bangalore.</div></footer>
</body></html>"""


def write(path, text):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


# ---------------------------------------------------------------- old Blogger posts
def clean_post(h):
    h = re.sub(r"<(\w+)([^>]*)>", lambda m: f"<{m.group(1)}>" if m.group(1).lower() in ("p", "b", "strong", "ul", "ol", "li", "br", "h2", "h3") else ("" if m.group(1).lower() in ("span", "div", "font") else f"<{m.group(1)}{m.group(2)}>"), h)
    h = re.sub(r"</(span|div|font)>", "", h)
    h = h.replace("&nbsp;", " ")
    h = re.sub(r"<p>\s*(<br\s*/?>)?\s*</p>", "", h)
    h = re.sub(r"(<br\s*/?>\s*){2,}", "</p><p>", h)
    return h.strip()


posts = []
feed = json.loads((ROOT / "blogger-export.json").read_text())
for e in feed["feed"]["entry"]:
    link = [l["href"] for l in e["link"] if l["rel"] == "alternate"][0]
    path = link.split("abhimanyudwivedi.com/")[1]  # keep the old URL so links still work
    title = e["title"]["$t"].strip()
    date = e["published"]["$t"][:10]
    posts.append({"title": title, "date": date, "path": "/" + path, "html": clean_post(e["content"]["$t"])})
posts.sort(key=lambda p: p["date"], reverse=True)


def nice(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%-d %b %Y")


for p in posts:
    body = f'<article class="post"><div class="eyebrow">Writing</div><h1>{E(p["title"])}</h1><p class="date">{nice(p["date"])}</p>{p["html"]}</article><p><a href="/writing/">All writing</a></p>'
    write(p["path"].lstrip("/"), page(p["title"] + " | Abhimanyu Dwivedi", body, "/writing/"))

# ---------------------------------------------------------------- sections
def stats_html():
    n = S["now"]
    cards = "".join(f'<div class="stat"><b>{E(s["value"])}</b><span>{E(s["label"])}</span></div>' for s in n["stats"])
    return f'<div class="stats">{cards}</div><p class="small">As of {E(n["asOf"])}. {E(n["note"])}</p>'


def contact_html():
    c = S["contact"]
    emails = "".join(f'<a class="pill" href="mailto:{E(m)}">{E(m)}</a>' for m in c["emails"])
    links = "".join(f'<a class="pill ghost" href="{E(l["href"])}" rel="me noopener" target="_blank">{E(l["label"])}</a>' for l in c["links"])
    return f'<section id="contact"><div class="eyebrow">Contact</div><h2>Say hello</h2><p>Questions about Zipply, a job search you are stuck on, or something you are building. I read everything.</p><p>{emails}</p><p>{links}</p></section>'


def reading_list(limit=None):
    items = S["reading"][:limit] if limit else S["reading"]
    lis = "".join(
        f'<li><h3>{E(b["title"])}<span class="tag{" done" if b["status"] == "read" else ""}">{E(b["status"])}</span></h3><div class="small">{E(b["author"])}</div><p class="small" style="margin:6px 0 0">{E(b["why"])}</p></li>'
        for b in items)
    return f'<ul class="plain">{lis}</ul>'


def updates_html(limit=None):
    out = []
    for u in (S["updates"][:limit] if limit else S["updates"]):
        paras = "".join(f"<p>{E(x)}</p>" for x in u["body"])
        out.append(f'<div class="card"><div class="date">{E(u["date"])}</div><h3 style="margin-top:4px">{E(u["title"])}</h3>{paras}</div>')
    return "".join(out)


# ---------------------------------------------------------------- home
building = "".join(
    f'<div class="card"><h3>{("<a href=%s>%s</a>" % (E(b["href"]), E(b["title"]))) if b["href"] else E(b["title"])}</h3><p>{E(b["body"])}</p></div>'
    for b in S["building"])
writing_list = "".join(f'<li><a href="{p["path"]}"><h3>{E(p["title"])}</h3></a><div class="date">{nice(p["date"])}</div></li>' for p in posts[:3])

home = f"""
<div class="hero"><img src="/img/abhi.jpg" alt="Abhimanyu Dwivedi"><div><div class="eyebrow">Founder, Zipply</div><h1>{E(S['tagline'])}</h1></div></div>
{''.join(f'<p class="lead">{E(x)}</p>' if i == 0 else f'<p>{E(x)}</p>' for i, x in enumerate(S['intro']))}
<section><div class="eyebrow">Where we're at</div><h2>Zipply, in numbers</h2>{stats_html()}<p><a href="/now/">What changed this week</a></p></section>
<section><div class="eyebrow">What I'm building</div><h2>Right now</h2>{building}</section>
<section><div class="eyebrow">Reading</div><h2>On my list</h2>{reading_list(3)}<p><a href="/reading/">The full list</a></p></section>
<section><div class="eyebrow">Writing</div><h2>Notes</h2><ul class="plain">{writing_list}</ul><p><a href="/writing/">All writing</a></p></section>
{contact_html()}
"""
write("index.html", page("Abhimanyu Dwivedi | Building Zipply in public", home, "/", " ".join(S["intro"][:1])))

now = f'<div class="eyebrow">Now</div><h1>Where we\'re at</h1><p class="lead">Short, dated updates on Zipply and whatever else I am working on. Newest first.</p><section style="margin-top:28px">{stats_html()}</section><section style="margin-top:36px">{updates_html()}</section>{contact_html()}'
write("now/index.html", page("Now | Abhimanyu Dwivedi", now, "/now/", "Dated updates on building Zipply in public."))

reading = f'<div class="eyebrow">Reading</div><h1>Books on my list</h1><p class="lead">What I am reading, what is next, and why each one made the list.</p>{reading_list()}'
write("reading/index.html", page("Reading | Abhimanyu Dwivedi", reading, "/reading/", "Books on Abhimanyu Dwivedi's reading list."))

wl = "".join(f'<li><a href="{p["path"]}"><h3>{E(p["title"])}</h3></a><div class="date">{nice(p["date"])}</div></li>' for p in posts)
write("writing/index.html", page("Writing | Abhimanyu Dwivedi", f'<div class="eyebrow">Writing</div><h1>Notes</h1><p class="lead">Things I have written down, mostly to think more clearly.</p><ul class="plain">{wl}</ul>', "/writing/", "Notes and essays by Abhimanyu Dwivedi."))

write("404.html", page("Not found | Abhimanyu Dwivedi", '<div class="eyebrow">404</div><h1>Nothing here</h1><p>That page moved or never existed. <a href="/">Go home</a>.</p>'))

urls = ["/", "/now/", "/reading/", "/writing/"] + [p["path"] for p in posts]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{S['url']}{u}</loc></url>" for u in urls) + "</urlset>")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {S['url']}/sitemap.xml\n")
print("built", len(urls), "pages")
