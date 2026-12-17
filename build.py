# -*- coding: utf-8 -*-
import os, shutil, json, html, textwrap, datetime, email.utils, re
from PIL import Image, ImageDraw, ImageFont
from data import *

OUT = "dist"
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree("src", OUT)
for f in ("favicon-32.png", ):
    pass

def esc(s): return html.escape(str(s), quote=True)
def U(p):
    if p == "/" or not p.endswith("/"): return p
    return p[:-1] + ".html"
def abs_(p): return SITE + U(p)
LINK = re.compile(r'(href|action)="(/[^"#?]*/)([#?][^"]*)?"')
def fix_links(h): return LINK.sub(lambda m: f'{m.group(1)}="{U(m.group(2))}{m.group(3) or ""}"', h)
PAGES = []      # (path, title, desc, type, date)
INDEX = []      # search index

SVG = {
 "sun": '<path d="M12 4V2M12 22v-2M4 12H2M22 12h-2M5.6 5.6L4.2 4.2M19.8 19.8l-1.4-1.4M5.6 18.4l-1.4 1.4M19.8 4.2l-1.4 1.4"/><circle cx="12" cy="12" r="4"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "chev": '<path d="M6 9l6 6 6-6"/>',
 "wa": '<path d="M12 3a9 9 0 00-7.7 13.6L3 21l4.5-1.2A9 9 0 1012 3z"/><path d="M9 8.5c.5 3 2.5 5 5.5 6l1.5-1.5-2-1-1 .7c-.8-.4-1.5-1.1-1.9-1.9l.7-1-1-2z"/>',
 "tg": '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/>',
 "x": '<path d="M4 4l16 16M20 4L4 20"/>',
 "fb": '<path d="M14 8h3V4h-3a4 4 0 00-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
 "li": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 11v6M8 8v.01M12 17v-6M12 13a3 3 0 016 0v4"/>',
 "rd": '<circle cx="12" cy="13" r="7"/><circle cx="9.5" cy="12.5" r="1"/><circle cx="14.5" cy="12.5" r="1"/><path d="M9.5 16c1.5 1 3.5 1 5 0M12 6l1-3 4 1"/>',
 "em": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "link": '<path d="M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3A4 4 0 0011 18.7l1-1"/>',
 "up": '<path d="M12 16V4M7 9l5-5 5 5M5 20h14"/>',
}
def ic(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SVG[k]}</svg>'

def ext(u): return f'href="{esc(u)}" target="_blank" rel="noopener noreferrer"' if u.startswith("http") else f'href="{esc(u)}"'

# ---------------- OG images ----------------
def font(bold, size):
    for p in ([ "/usr/share/fonts/opentype/inter/Inter-Bold.otf" ] if bold else ["/usr/share/fonts/opentype/inter/Inter-Regular.otf"]) + ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
LOGO = Image.open("src/assets/logo-256.png").convert("RGBA")
os.makedirs(OUT + "/assets/og", exist_ok=True)
def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def og(slug, title, kind, desc=""):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#070d1a"); px = im.load()
    for y in range(H):
        for x in range(0, W):
            t = min(1, max(0, (x / W * .6 + y / H * .4)))
            px[x, y] = (int(7 + (10 - 7) * t * .8), int(13 + (58 - 13) * t * .9), int(26 + (130 - 26) * t))
    d = ImageDraw.Draw(im)
    im.paste(LOGO.resize((96, 96)), (64, 54), LOGO.resize((96, 96)))
    d.text((176, 74), "Enjhine", font=font(True, 40), fill="#ffffff"); d.text((176 + d.textlength("Enjhine ", font=font(True, 40)), 74), "Learn", font=font(True, 40), fill="#2de0b0")
    pf = font(True, 24); pw = d.textlength(kind, font=pf) + 36
    d.rounded_rectangle((W - 64 - pw, 66, W - 64, 116), 25, fill="#2de0b0"); d.text((W - 64 - pw + 18, 78), kind, font=pf, fill="#04271d")
    tf = font(True, 66); lines = wrap(d, title, tf, W - 128)[:3]
    y = 190
    for ln in lines: d.text((64, y), ln, font=tf, fill="#ffffff"); y += 80
    if desc and len(lines) < 3:
        df = font(False, 30)
        for ln in wrap(d, desc, df, W - 128)[:2]: d.text((64, y + 10), ln, font=df, fill="#b8c8e6"); y += 42
    d.rectangle((64, H - 96, 264, H - 90), fill="#ffc233")
    d.text((64, H - 70), SITE.replace("https://", "") + "   ·   Linux · DevOps · Cybersecurity", font=font(False, 28), fill="#9fb2d6")
    fn = f"assets/og/{slug}.png"; im.save(f"{OUT}/{fn}", optimize=True)
    return "/" + fn

# ---------------- layout ----------------
def head(title, desc, path, image, ld=(), typ="website", noindex=False):
    t = esc(title)
    lds = "\n".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in ld)
    return f'''<!doctype html>
<html lang="en" data-theme="dark" data-site="{SITE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{abs_(path)}">
<meta name="robots" content="{'noindex, nofollow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1'}">
<meta name="author" content="Enjhine">
<meta name="theme-color" content="#0a3a82">
<!-- Site verification -->
<meta name="google-site-verification" content="50ii_N7Eu3XjpjBhAQC2c0mCzG08ZrXQAeyofp_9hcs">
<meta name="msvalidate.01" content="E9411F953448412F854C1FBA584B1383">
<meta name="yandex-verification" content="288ee8070dd8330c">
<meta name="google-adsense-account" content="{PUB}">
<!-- Icons -->
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<!-- Feeds -->
<link rel="alternate" type="application/rss+xml" title="Enjhine Learn RSS" href="/rss.xml">
<link rel="alternate" type="application/atom+xml" title="Enjhine Learn Atom" href="/atom.xml">
<!-- Social cards -->
<meta property="og:site_name" content="Enjhine Learn">
<meta property="og:type" content="{typ}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{abs_(path)}">
<meta property="og:image" content="{abs_(image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{abs_(image)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("consent","default",{{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",wait_for_update:500}});</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>
{lds}
</head>'''

def header(cur):
    mega = "".join(f'<a href="/learn/{t["slug"]}/"><i>{esc(t["g"])}</i>{esc(t["name"])}</a>' for t in TOPICS)
    def a(h, l): return f'<li><a href="{h}"' + (' aria-current="page"' if cur == h else "") + f'>{l}</a></li>'
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap nav">
<a class="brand notranslate" href="/" translate="no"><img src="/assets/logo.png" width="36" height="36" alt="Enjhine logo"><span>Enjhine<b> Learn</b></span></a>
<ul class="menu" id="menu">
<li class="has-mega"><button type="button" aria-expanded="false" aria-haspopup="true">Learn {ic("chev").replace('<svg','<svg width="14" height="14"')}</button>
<div class="mega"><div class="wrap"><div class="mega-grid">{mega}</div><p style="margin:16px 0 0"><a href="/learn/">Browse all learning paths &rarr;</a></p></div></div></li>
{a("/labs/","Practice Labs")}{a("/playgrounds/","Playgrounds")}{a("/tutorials/","Tutorials")}{a("/cheatsheets/","Cheat Sheets")}{a("/guides/","Guides")}{a("/community/","Community")}
</ul>
<div class="tools">
<a class="ibtn" href="/search/" aria-label="Search">{ic("search")}</a>
<select class="lang notranslate" id="lang" aria-label="Language" translate="no"></select>
<button class="ibtn" id="theme" type="button" aria-label="Toggle light or dark theme">{ic("sun")}</button>
<button class="ibtn burger" id="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu">{ic("menu")}</button>
</div></div></header>
<main id="main">'''

def footer():
    learn = "".join(f'<li><a href="/learn/{t["slug"]}/">{esc(t["name"])}</a></li>' for t in TOPICS[:7])
    ex = "".join(f'<a {ext(u)}>{esc(n)}</a>' for n, u in FOOT_EXT)
    return f'''</main>
<footer class="ftr"><div class="wrap">
<div class="fgrid">
<div><a class="brand notranslate" href="/" translate="no" style="margin-bottom:12px"><img src="/assets/logo.png" width="36" height="36" alt="Enjhine logo" loading="lazy"><span>Enjhine<b> Learn</b></span></a>
<p>Learn Linux, DevOps and cybersecurity with hands-on labs. Enjhine is an independent learning guide that links to practice labs, playgrounds and cheat sheets.</p></div>
<div><h3>LEARN</h3><ul>{learn}<li><a href="/learn/">All paths</a></li></ul></div>
<div><h3>EXPLORE</h3><ul><li><a href="/labs/">Practice Labs</a></li><li><a href="/playgrounds/">Playgrounds</a></li><li><a href="/tutorials/">Tutorials</a></li><li><a href="/cheatsheets/">Cheat Sheets</a></li><li><a href="/guides/">Guides</a></li><li><a href="/community/">Community</a></li><li><a href="/search/">Search</a></li></ul></div>
<div><h3>ENJHINE</h3><ul><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy Policy</a></li><li><a href="/terms/">Terms</a></li><li><a href="/disclaimer/">Disclaimer</a></li><li><a href="/sitemap/">Sitemap</a></li><li><a href="/rss.xml">RSS</a> &middot; <a href="/atom.xml">Atom</a></li><li><a href="/ads.txt">ads.txt</a></li></ul></div>
</div>
<div class="fext"><span style="color:var(--text)">MORE PRACTICE (LABEX):</span>{ex}</div>
<div class="fbot"><span>&copy; 2026 Enjhine. All rights reserved. Third-party names belong to their owners.</span><span>Copying is limited to short excerpts with source attribution.</span></div>
</div></footer>
<div class="modal" id="share" role="dialog" aria-modal="true" aria-labelledby="sh-h"><div class="mbox">
<div class="mhead"><h3 id="sh-h">Share this page</h3><button class="ibtn" id="sc-close" type="button" aria-label="Close">&times;</button></div>
<div class="scard"><img id="sc-img" alt="" width="1200" height="630"><div><b id="sc-title"></b><span id="sc-desc"></span><small id="sc-host"></small></div></div>
<div class="sgrid">
<a data-s="wa" target="_blank" rel="noopener">{ic("wa")}WhatsApp</a><a data-s="tg" target="_blank" rel="noopener">{ic("tg")}Telegram</a>
<a data-s="x" target="_blank" rel="noopener">{ic("x")}X</a><a data-s="fb" target="_blank" rel="noopener">{ic("fb")}Facebook</a>
<a data-s="li" target="_blank" rel="noopener">{ic("li")}LinkedIn</a><a data-s="rd" target="_blank" rel="noopener">{ic("rd")}Reddit</a>
<a data-s="em">{ic("em")}Email</a><button type="button" id="sc-native" hidden>{ic("up")}More</button></div>
<div class="urlrow"><input id="sc-url" readonly aria-label="Page link"><button class="btn sm" id="sc-copy" type="button">Copy link</button></div>
</div></div>
<div class="consent" id="consent" role="region" aria-label="Cookie consent"><p>We use cookies for ads and to remember your settings. You can accept personalised ads or keep only essential cookies. See our <a href="/privacy/">Privacy Policy</a>.</p><button class="btn alt sm" data-consent="denied" type="button">Essential only</button><button class="btn sm" data-consent="granted" type="button">Accept</button></div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div id="gt-el"></div>
<script src="/assets/js/main.js" defer></script>
</body>
</html>'''

def write(path, content):
    f = os.path.join(OUT, "index.html") if path == "/" else os.path.join(OUT, U(path).lstrip("/"))
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf8").write(fix_links(content))

def page(path, title, desc, body, kind="Page", ld=(), typ="website", nav=None, noindex=False, date=TODAY, idx=True, ogtitle=None):
    slug = "home" if path == "/" else path.strip("/").replace("/", "-")
    image = og(slug, ogtitle or title, kind, desc) if not noindex else "/assets/og-image.png"
    full = title if title.startswith("Enjhine") else f"{title} | Enjhine Learn"
    write(path, head(full, desc, path, image, ld, typ, noindex) + "\n" + header(nav or path) + body + footer())
    if not noindex:
        PAGES.append((path, title, desc, typ, date))
        if idx: INDEX.append(dict(t=title, d=desc, k=kind, u=U(path), y=kind))

def crumbs(items):
    h = "".join((f'<a href="{u}">{esc(n)}</a><s>/</s>' if i < len(items) - 1 else f'<span>{esc(n)}</span>') for i, (n, u) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb">{h}</nav>'
def crumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": abs_(u)} for i, (n, u) in enumerate(items)]}
def phead(items, h1, lead="", bar=True, meta=""):
    b = '''<div class="bar" id="tts-bar"><button class="btn sm" id="tts-play" type="button">Listen</button><button class="btn alt sm" id="tts-pause" type="button" disabled>Pause</button><button class="btn alt sm" id="tts-stop" type="button" disabled>Stop</button><select id="tts-rate" aria-label="Speech speed"><option value="0.85">0.85x</option><option value="1" selected>1x</option><option value="1.25">1.25x</option><option value="1.5">1.5x</option></select><button class="btn alt sm" data-share type="button">Share</button><button class="btn alt sm" data-copylink type="button">Copy link</button></div>''' if bar else ""
    return f'<div class="phead"><div class="wrap">{crumbs(items)}<h1>{esc(h1)}</h1>{f"<p class=lead>{esc(lead)}</p>" if lead else ""}{f"<p class=meta>{meta}</p>" if meta else ""}{b}</div></div>'
def ad():
    return f'<aside class="ad" aria-label="Advertisement"><small>Advertisement</small><ins class="adsbygoogle" style="display:block" data-ad-client="{PUB}" data-ad-slot="{SLOT}" data-ad-format="auto" data-full-width-responsive="true"></ins></aside>'
def rlist(items, cols=True):
    return f'<ul class="rlist{" cols" if cols else ""}">' + "".join(f'<li><a {ext(r["u"])}><span>{esc(r["t"])}</span><small>{esc(r["k"])} &#8599;</small></a></li>' for r in items) + "</ul>"
KLAB = {"Learn":"Learn","Course":"Courses","Free lab":"Free labs","Project":"Projects","Exercise":"Exercises","Playground":"Playgrounds","Cheat sheet":"Cheat sheets","Tutorial":"Tutorials","Interview":"Interview questions","Community":"Community"}
KINDS = ["Learn", "Course", "Free lab", "Project", "Exercise", "Playground", "Cheat sheet", "Tutorial", "Interview", "Community"]
def by(kinds): return [r for r in RES if r["k"] in kinds]

for r in RES: INDEX.append(dict(t=r["t"], d=f'{r["k"]} on LabEx', k=r["topic"] + " " + r["k"], u=r["u"], y=r["k"] + " ↗"))

ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": abs_("/#org"), "name": "Enjhine", "url": abs_("/"), "logo": abs_("/assets/logo-256.png"), "email": EMAIL}
WEB = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": abs_("/"), "inLanguage": "en", "publisher": {"@id": abs_("/#org")},
       "potentialAction": {"@type": "SearchAction", "target": abs_("/search/") + "?q={search_term_string}", "query-input": "required name=search_term_string"}}

# ---------------- HOME ----------------
def topic_card(t): return f'<a class="card" href="/learn/{t["slug"]}/"><div class="glyph">{esc(t["g"])}</div><h3>{esc(t["name"])}</h3><p>{esc(t["tag"])}</p></a>'
home = f'''
<section class="hero"><div class="wrap hero-grid">
<div><span class="kicker">// hands-on learning guide</span>
<h1>Learn <em>Linux, DevOps &amp; Cybersecurity</em> with Hands-on Labs</h1>
<p class="lead">Follow clear learning paths, then practise in real terminals, playgrounds and free labs. Enjhine curates the best way in, from your first command to cloud and security skills.</p>
<form class="sbox" action="/search/" method="get" role="search"><input name="q" type="search" placeholder="Search Docker, Kubernetes, Nmap, Git…" aria-label="Search"><button class="btn sm" type="submit">Search</button></form>
<div class="chips">{"".join(f'<a class="chip" href="/learn/{s}/">{n}</a>' for s,n in [("linux","linux"),("docker","docker"),("kubernetes","kubernetes"),("cybersecurity","cybersecurity"),("devops","devops"),("git","git"),("python","python")])}</div>
<p style="margin-top:22px"><a class="btn go" href="/labs/">Start practising free</a> <a class="btn alt" href="/learn/">Explore learning paths</a></p></div>
<div class="term" aria-hidden="true"><div class="term-bar"><i></i><i></i><i></i><span>student@lab ~</span></div><div class="term-body" id="term-body"></div></div>
</div></section>

<section><div class="wrap"><div class="sec-head"><span class="kicker">// learning paths</span><h2>Pick a path and start building</h2><p>Each path explains what to learn, in what order, and where to practise it.</p></div>
<div class="grid g4">{"".join(topic_card(t) for t in TOPICS)}</div></div></section>

<section class="alt-bg"><div class="wrap"><div class="sec-head"><span class="kicker">// certification prep</span><h2>Practice for industry exams</h2><p>Hands-on exercises that match the skills tested in popular Linux certifications.</p></div>
<div class="grid g3">
<a class="card" {ext(LB+"/courses/rhcsa-certification-exam-practice-exercises")}><span class="tag">Course &#8599;</span><h3>RHCSA Practice Exam</h3><p>Practise Red Hat system administration tasks under realistic conditions.</p></a>
<a class="card" {ext(LB+"/courses/comptia-linux-plus-training-labs")}><span class="tag">Course &#8599;</span><h3>CompTIA Linux+ Training Labs</h3><p>Build the command-line and administration skills covered by Linux+.</p></a>
<a class="card" {ext(LB+"/courses/linux-basic-commands-practice-online")}><span class="tag">Course &#8599;</span><h3>Linux Commands Practice</h3><p>Drill the basic commands until they become muscle memory.</p></a>
</div></div></section>

<section><div class="wrap"><div class="sec-head"><span class="kicker">// practice labs</span><h2>Learn by doing</h2><p>Projects, free labs and cheat sheets keep you moving from theory to real skills.</p></div>
<div class="grid g3">
<div><p class="col-h">PROJECTS</p>{rlist(by(["Project"])[:5],False)}<p style="margin-top:12px"><a href="/labs/">All practice labs &rarr;</a></p></div>
<div><p class="col-h">FREE LABS</p>{rlist(by(["Free lab"])[:6],False)}<p style="margin-top:12px"><a href="/labs/">All free labs &rarr;</a></p></div>
<div><p class="col-h">CHEAT SHEETS</p>{rlist(by(["Cheat sheet"])[:6],False)}<p style="margin-top:12px"><a href="/cheatsheets/">All cheat sheets &rarr;</a></p></div>
</div></div></section>

<section class="alt-bg"><div class="wrap"><div class="sec-head"><span class="kicker">// playgrounds</span><h2>Online terminals and playgrounds</h2><p>Open a ready-made environment in your browser. No installation needed.</p></div>
{rlist(by(["Playground"]))}<p style="margin-top:16px"><a href="/playgrounds/">See all playgrounds &rarr;</a></p></div></section>

<section><div class="wrap"><div class="grid g2">
<div><span class="kicker">// tutorials</span><h2>Tutorials</h2>{rlist(by(["Tutorial"]),False)}</div>
<div><span class="kicker">// interview prep</span><h2>Interview questions</h2>{rlist(by(["Interview"]),False)}</div></div></div></section>

<section class="alt-bg"><div class="wrap"><div class="sec-head"><span class="kicker">// guides</span><h2>Latest Enjhine guides</h2><p>Short, original explainers written for beginners.</p></div>
<div class="grid g3">{"".join(f'<a class="card" href="/guides/{g["slug"]}/"><span class="tag">{g["min"]} min read</span><h3>{esc(g["title"])}</h3><p>{esc(g["desc"])}</p></a>' for g in GUIDES[:6])}</div></div></section>

<section><div class="wrap"><div class="sec-head"><span class="kicker">// how it works</span><h2>Learn, practise, prove it</h2></div>
<ol class="steps"><li><h3>Learn the concept</h3><p>Read the path overview and guides to understand what each tool does and why.</p></li><li><h3>Practise hands-on</h3><p>Open a playground or lab and run real commands instead of only reading about them.</p></li><li><h3>Prove your skills</h3><p>Build a small project or sit a practice exam to check what you really know.</p></li></ol>
{ad()}
<div class="cta"><h2>Ready to open your first terminal?</h2><p>Start with Linux, the foundation of DevOps and security, and work your way up.</p><a class="btn go" href="/learn/linux/">Start with Linux</a> <a class="btn alt" href="/guides/devops-learning-path-in-90-days/">See the 90-day plan</a></div>
</div></section>'''
page("/", "Enjhine Learn: Learn Linux, DevOps & Cybersecurity with Hands-on Labs",
     "Learn Linux, Docker, Kubernetes, DevOps and cybersecurity with clear learning paths, free labs, playgrounds, cheat sheets and interview prep.",
     home, kind="Home", ld=[ORG, WEB], ogtitle="Learn Linux, DevOps & Cybersecurity with Hands-on Labs", idx=False)

# ---------------- LEARN index + topics ----------------
body = phead([("Home", "/"), ("Learn", "/learn/")], "Learning paths", "Choose a technology, follow the roadmap and practise in a real environment.", bar=True) + \
  f'<section><div class="wrap tts-root"><div class="grid g4">{"".join(topic_card(t) for t in TOPICS)}</div>{ad()}<h2>Courses and exam practice</h2>{rlist(by(["Course"]))}</div></section>'
page("/learn/", "Learning Paths: Linux, Docker, Kubernetes, DevOps & More", "Browse learning paths for Linux, Docker, Kubernetes, cybersecurity, DevOps, CompTIA, Kali Linux, AWS, Git, Ansible and Python.", body, kind="Learn", ld=[crumb_ld([("Home", "/"), ("Learn", "/learn/")])])

def code_html(c, lang="bash"): return f'<pre><code class="language-{lang}">{esc(c)}</code></pre>'
for t in TOPICS:
    path = f'/learn/{t["slug"]}/'
    rs = [r for r in RES if r["topic"] == t["slug"]]
    groups = "".join(f'<h3>{KLAB[k]}</h3>{rlist([r for r in rs if r["k"]==k], False)}' for k in KINDS if any(r["k"] == k for r in rs))
    related = [g for g in GUIDES if g["topic"] == t["slug"]]
    faq = "".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in t["faq"])
    desc = f'{t["tag"]} A beginner roadmap, commands to try and hands-on labs for {t["name"]}.'
    main = f'''<div class="prose tts-root"><p>{esc(t["intro"])}</p>
<h2>Why learn {esc(t["name"])}</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in t["why"])}</ul>
<h2>{esc(t["name"])} learning roadmap</h2><ol>{"".join(f"<li>{esc(x)}</li>" for x in t["road"])}</ol>
<h2>Commands to try</h2><p>Run these in a practice terminal, one at a time, and read the output.</p>{code_html(t["code"], t["lang"])}
{ad()}
<h2>Hands-on practice resources</h2><p>These external resources let you practise {esc(t["name"])} in a browser-based environment.</p>{groups}
<h2>Frequently asked questions</h2>{faq}</div>'''
    side = f'''<aside class="aside"><div class="card"><span class="tag">Start here</span><h3>Practise {esc(t["name"])} now</h3>{rlist(rs[:3], False)}</div>
<div class="card"><h3>More paths</h3><ul class="rlist">{"".join(f'<li><a href="/learn/{o["slug"]}/"><span>{esc(o["name"])}</span><small>{esc(o["g"])}</small></a></li>' for o in TOPICS if o is not t)[:100000]}</ul></div>
{"".join(f'<a class="card" href="/guides/{g["slug"]}/"><span class="tag">Guide</span><h3>{esc(g["title"])}</h3></a>' for g in related)}</aside>'''
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    course = {"@context": "https://schema.org", "@type": "LearningResource", "name": f'Learn {t["name"]}', "description": t["intro"], "inLanguage": "en", "learningResourceType": "Learning path", "provider": {"@id": abs_("/#org")}, "url": abs_(path)}
    page(path, f'Learn {t["name"]}: Roadmap, Commands & Hands-on Labs', desc, phead([("Home", "/"), ("Learn", "/learn/"), (t["name"], path)], f'Learn {t["name"]}', t["tag"]) + f'<div class="wrap layout">{main}{side}</div>',
         kind=f'Learn {t["name"]}', ld=[crumb_ld([("Home", "/"), ("Learn", "/learn/"), (t["name"], path)]), faq_ld, course], nav="/learn/", ogtitle=f'Learn {t["name"]}')

# ---------------- directory pages ----------------
def directory(path, title, h1, lead, desc, sections, kind, nav=None):
    s = "".join(f'<h2>{esc(h)}</h2><p class="muted">{esc(p)}</p>{rlist(items)}' + (ad() if i == 0 else "") for i, (h, p, items) in enumerate(sections))
    body = phead([("Home", "/"), (h1, path)], h1, lead) + f'<section><div class="wrap tts-root">{s}<div class="callout" data-notts>Links on this page open external practice platforms in a new tab. Enjhine is not responsible for their content or availability.</div></div></section>'
    page(path, title, desc, body, kind=kind, ld=[crumb_ld([("Home", "/"), (h1, path)])])
directory("/labs/", "Practice Labs: Projects, Free Labs & Exercises", "Practice Labs", "Build real skills with guided projects, free labs and exercises.", "Hands-on practice for Linux, Python, Git, Docker, Kubernetes, Kali Linux, Wireshark, Nmap and cybersecurity: projects, free labs and exercises.",
  [("Free labs", "Short guided labs you can start immediately.", by(["Free lab"])), ("Projects", "Longer builds that combine several skills.", by(["Project"])), ("Exercises and courses", "Drills and exam-style practice.", by(["Exercise", "Course"]))], "Labs")
directory("/playgrounds/", "Online Playgrounds: Linux, Docker, Kubernetes, Kali & More", "Playgrounds", "Ready-made environments that run in your browser.", "Open online terminals and playgrounds for Linux, Kali, Docker, Kubernetes, Ansible, Jenkins, Python, Nmap, Wireshark, databases and Git.",
  [("Online playgrounds", "Experiment freely without installing anything.", by(["Playground"]))], "Playgrounds")
directory("/tutorials/", "Tutorials & Interview Questions for Linux, Docker, Kubernetes", "Tutorials", "Step-by-step tutorials and interview preparation.", "Tutorials for Linux, Docker, Kubernetes, DevOps and Wireshark, plus interview questions for Java, Python, Docker, Kubernetes, Linux and MongoDB.",
  [("Tutorials", "Follow along with practical walkthroughs.", by(["Tutorial"])), ("Interview questions", "Check what you know before the interview.", by(["Interview"]))], "Tutorials")
directory("/cheatsheets/", "Cheat Sheets: Linux, Bash, Git, Docker, Kubernetes, Nmap & More", "Cheat Sheets", "Quick references for the commands you use most.", "Command cheat sheets for Linux, Bash, Python, Git, Docker, Kubernetes, Nmap, Ansible and SQLite.",
  [("Cheat sheets", "Keep these open while you practise.", by(["Cheat sheet"]))], "Cheat Sheets")
directory("/community/", "Community: Linux Journey, Exercises, Forum & Flashcards", "Community", "Learn with others and test yourself.", "Community and study tools: Linux Journey, coding exercises, discussion forum, flashcards and more free labs.",
  [("Community and study tools", "Ask questions, review with flashcards and follow guided journeys.", by(["Community"]))], "Community")

# ---------------- guides ----------------
def render_body(b):
    o = []
    for k, v in b:
        if k == "p": o.append(f"<p>{esc(v)}</p>")
        elif k == "h2": o.append(f"<h2>{esc(v)}</h2>")
        elif k == "ul": o.append("<ul>" + "".join(f"<li>{esc(i)}</li>" for i in v) + "</ul>")
        elif k == "ol": o.append("<ol>" + "".join(f"<li>{esc(i)}</li>" for i in v) + "</ol>")
        elif k == "code": o.append(code_html(v, "yaml" if v.startswith("apiVersion") else "bash"))
        elif k == "callout": o.append(f'<div class="callout">{esc(v)}</div>')
    return "".join(o)
gcards = "".join(f'<a class="card" href="/guides/{g["slug"]}/"><span class="tag">{g["min"]} min read</span><h3>{esc(g["title"])}</h3><p>{esc(g["desc"])}</p></a>' for g in GUIDES)
page("/guides/", "Guides: Linux, Docker, Kubernetes, Git & DevOps for Beginners", "Original beginner guides on Linux commands, Docker, Kubernetes, Git workflows, ethical hacking safety and DevOps learning paths.",
     phead([("Home", "/"), ("Guides", "/guides/")], "Guides", "Short, practical explainers for beginners.") + f'<section><div class="wrap tts-root"><div class="grid g3">{gcards}</div>{ad()}</div></section>', kind="Guides", ld=[crumb_ld([("Home", "/"), ("Guides", "/guides/")])])
for g in GUIDES:
    path = f'/guides/{g["slug"]}/'; t = TOPIC[g["topic"]]
    art = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"], "datePublished": g["date"], "dateModified": g["date"], "inLanguage": "en", "image": abs_(f'/assets/og/guides-{g["slug"]}.png'), "mainEntityOfPage": abs_(path), "author": {"@type": "Organization", "name": "Enjhine"}, "publisher": {"@type": "Organization", "name": "Enjhine", "logo": {"@type": "ImageObject", "url": abs_("/assets/logo-256.png")}}}
    body = phead([("Home", "/"), ("Guides", "/guides/"), (g["title"], path)], g["title"], g["desc"], meta=f'By Enjhine Editorial &middot; <time datetime="{g["date"]}">{datetime.date.fromisoformat(g["date"]).strftime("%B %d, %Y").replace(" 0"," ")}</time> &middot; {g["min"]} min read') + \
      f'''<div class="wrap layout"><article class="prose tts-root">{render_body(g["body"][:3])}{ad()}{render_body(g["body"][3:])}
<div class="callout" data-notts>Want to practise this? Open the <a href="/learn/{t["slug"]}/">{esc(t["name"])} learning path</a> for labs and playgrounds.</div></article>
<aside class="aside"><a class="card" href="/learn/{t["slug"]}/"><span class="tag">Learning path</span><h3>Learn {esc(t["name"])}</h3><p>{esc(t["tag"])}</p></a>{"".join(f'<a class="card" href="/guides/{o["slug"]}/"><span class="tag">Guide</span><h3>{esc(o["title"])}</h3></a>' for o in GUIDES if o is not g)[:6000]}</aside></div>'''
    page(path, g["title"], g["desc"], body, kind="Guide", typ="article", ld=[crumb_ld([("Home", "/"), ("Guides", "/guides/"), (g["title"], path)]), art], nav="/guides/", date=g["date"], ogtitle=g["title"])

# ---------------- search ----------------
page("/search/", "Search Enjhine Learn", "Search learning paths, guides, labs, playgrounds, tutorials and cheat sheets.",
     phead([("Home", "/"), ("Search", "/search/")], "Search", "Find a topic, tool or resource.", bar=False) + '<section><div class="wrap narrow"><form class="sbox" action="/search/" method="get" role="search"><input id="q" name="q" type="search" placeholder="Search…" aria-label="Search" autofocus><button class="btn sm" type="submit">Search</button></form><p class="muted" id="rcount" style="margin:18px 0" aria-live="polite"></p><ul class="rlist" id="results"></ul></div></section>', kind="Search", idx=False, noindex=True)

# ---------------- static pages ----------------
def static(path, title, h1, desc, inner, kind):
    body = phead([("Home", "/"), (h1, path)], h1, bar=True) + f'<section><div class="wrap narrow"><div class="prose tts-root">{inner}</div></div></section>'
    page(path, title, desc, body, kind=kind, ld=[crumb_ld([("Home", "/"), (h1, path)])], idx=False)
static("/about/", "About Enjhine Learn", "About Enjhine Learn", "Enjhine Learn is an independent guide to learning Linux, DevOps and cybersecurity through hands-on practice.", '''
<p>Enjhine Learn helps beginners and career changers learn Linux, DevOps and cybersecurity by doing. We organise learning paths, explain core concepts in plain English and point to browser-based labs, playgrounds and cheat sheets where you can practise safely.</p>
<h2>What we do</h2><ul><li>Write original learning paths and guides for each technology.</li><li>Curate practice resources such as labs, playgrounds, tutorials and cheat sheets.</li><li>Keep security topics ethical, legal and defence-minded.</li></ul>
<h2>Independence</h2><p>Enjhine is an independent project. Practice platforms we link to are operated by their own owners, and their names and trademarks belong to them.</p>
<h2>Accuracy</h2><p>We aim to be correct and up to date, but tools change quickly. If you spot a mistake, please <a href="/contact/">tell us</a> and we will review it.</p>''', "About")
static("/contact/", "Contact Enjhine Learn", "Contact us", "Contact the Enjhine Learn team with corrections, suggestions or partnership questions.", f'''
<p>We read every message. Use the form below or write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<form id="cf" class="card" data-allowcopy style="display:grid;gap:12px;margin-top:20px">
<label>Name<br><input name="n" required style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--text)"></label>
<label>Message<br><textarea name="m" rows="5" required style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--text)"></textarea></label>
<button class="btn" type="submit">Send by email</button></form>
<script>document.getElementById("cf").addEventListener("submit",function(e){{e.preventDefault();var f=e.target;location.href="mailto:{EMAIL}?subject="+encodeURIComponent("Enjhine Learn: message from "+f.n.value)+"&body="+encodeURIComponent(f.m.value)}});</script>''', "Contact")
static("/privacy/", "Privacy Policy", "Privacy Policy", "How Enjhine Learn handles data, cookies, advertising and translation features.", f'''
<p>Last updated: {TODAY}. This policy explains what happens when you use this website.</p>
<h2>Information we collect</h2><p>We do not require an account and do not store personal data on our servers. If you email us, we receive the information you send.</p>
<h2>Local storage</h2><p>Your browser stores your theme, language and cookie choice locally so the site can remember them.</p>
<h2>Advertising</h2><p>We use Google AdSense. Google and its partners may use cookies to show ads. Ad cookies are off until you accept them in the consent banner. You can manage ad personalisation at <a href="https://adssettings.google.com" target="_blank" rel="noopener">adssettings.google.com</a> and read <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">how Google uses data from partner sites</a>.</p>
<h2>Translation</h2><p>If you choose a language other than English, the page text is sent to Google Translate to produce the translation. Review Google's privacy policy before using it.</p>
<h2>Audio</h2><p>The Listen feature uses your browser's built-in speech engine. Depending on your browser, speech may be processed on your device or by your browser vendor.</p>
<h2>External links</h2><p>We link to third-party practice platforms. Their privacy practices are their own.</p>
<h2>Contact</h2><p>Questions about privacy: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>''', "Legal")
static("/terms/", "Terms of Use", "Terms of Use", "Terms for using Enjhine Learn, including content use, copying limits and external links.", '''
<p>By using this website you agree to these terms.</p>
<h2>Content</h2><p>Text, code examples, graphics and design on Enjhine Learn are owned by Enjhine unless stated otherwise. You may read, share links and quote short excerpts with a clear link to the source.</p>
<h2>Copying</h2><p>Copying large parts of the site, republishing articles or scraping content is not allowed without written permission. The site limits copy actions to short excerpts and adds source attribution automatically. Code blocks can be copied with their Copy button.</p>
<h2>External links</h2><p>Links to third-party platforms are provided for convenience. We do not control those sites and are not responsible for their content, availability or terms.</p>
<h2>Security topics</h2><p>Security information is for education and defence. Use techniques only on systems you own or have written permission to test.</p>
<h2>No warranty</h2><p>The site is provided as is. We try to keep information accurate but do not guarantee it is complete or error-free.</p>''', "Legal")
static("/disclaimer/", "Disclaimer", "Disclaimer", "Educational disclaimer, independence statement and security-testing warning for Enjhine Learn.", '''
<p>Enjhine Learn publishes educational material. It is not professional, legal or certification-body advice.</p>
<h2>Independence</h2><p>Enjhine is independent and unaffiliated with the practice platforms, certification bodies or software vendors mentioned, unless explicitly stated. Product and company names are trademarks of their owners.</p>
<h2>Commands and labs</h2><p>Run commands in disposable practice environments first. Commands such as rm, dd or firewall changes can cause data loss or lock you out of a system.</p>
<h2>Security testing</h2><p>Only test systems you own or are explicitly authorised to test. Unauthorised access is illegal in most countries.</p>
<h2>Exams</h2><p>Exam objectives change. Always confirm current objectives with the official certification provider.</p>''', "Legal")

# ---------------- sitemap html + 404 ----------------
def sitemap_html():
    items = sorted(PAGES, key=lambda p: p[0])
    lis = "".join(f'<li><a href="{p}"><span>{esc(t)}</span><small>{U(p)}</small></a></li>' for p, t, *_ in items)
    body = phead([("Home", "/"), ("Sitemap", "/sitemap/")], "Sitemap", "All pages on Enjhine Learn.", bar=False) + f'<section><div class="wrap"><ul class="rlist cols">{lis}</ul><p style="margin-top:24px"><a href="/sitemap.xml">sitemap.xml</a> &middot; <a href="/sitemap.txt">sitemap.txt</a> &middot; <a href="/rss.xml">RSS</a> &middot; <a href="/atom.xml">Atom</a></p></div></section>'
    page("/sitemap/", "Sitemap", "Complete list of pages on Enjhine Learn.", body, kind="Sitemap", idx=False)
PAGES.append(("/sitemap/", "Sitemap", "", "website", TODAY)); sitemap_html()
seen = set(); PAGES[:] = [p for p in PAGES if not (p[0] in seen or seen.add(p[0]))]
write("/404.html", head("Page not found | Enjhine Learn", "The page you are looking for does not exist.", "/404.html", "/assets/og-image.png", noindex=True) + "\n" + header("") +
      '<section><div class="wrap narrow" style="text-align:center;padding:60px 0"><p class="mono" style="color:var(--accent)">$ cd /missing-page<br>bash: cd: No such file or directory</p><h1>404: page not found</h1><p class="muted">The link may be broken or the page has moved.</p><a class="btn" href="/">Back to home</a> <a class="btn alt" href="/search/">Search</a></div></section>' + footer())
shutil.copy(OUT + "/assets/og/home.png", OUT + "/assets/og-image.png")

# ---------------- feeds & machine files ----------------
json.dump(INDEX, open(OUT + "/assets/js/search-index.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
open(OUT + "/ads.txt", "w").write("google.com, pub-9308517202792186, DIRECT, f08c47fec0942fa0\n")
open(OUT + "/robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /search.html\n\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/sitemap.txt\n")
open(OUT + "/sitemap.txt", "w").write("\n".join(abs_(p[0]) for p in PAGES) + "\n")
open(OUT + "/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(
    f'  <url><loc>{abs_(p[0])}</loc><lastmod>{p[4]}</lastmod><changefreq>{"weekly" if p[0]=="/" else "monthly"}</changefreq><priority>{"1.0" if p[0]=="/" else "0.8" if p[0].startswith("/learn/") else "0.6"}</priority></url>' for p in PAGES) + "\n</urlset>\n")
feed_items = sorted([p for p in PAGES if p[0].startswith(("/guides/", "/learn/")) and p[0].count("/") == 3], key=lambda p: p[4], reverse=True)
rfc = lambda d: email.utils.format_datetime(datetime.datetime.fromisoformat(d + "T08:00:00+00:00"))
open(OUT + "/rss.xml", "w", encoding="utf8").write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
  f'<title>{NAME}</title><link>{SITE}/</link><description>Learn Linux, DevOps and cybersecurity with hands-on labs.</description><language>en</language><lastBuildDate>{rfc(TODAY)}</lastBuildDate>\n<atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>\n'
  f'<image><url>{SITE}/assets/logo-256.png</url><title>{NAME}</title><link>{SITE}/</link></image>\n' +
  "".join(f'<item><title>{esc(t)}</title><link>{abs_(p)}</link><guid isPermaLink="true">{abs_(p)}</guid><pubDate>{rfc(d)}</pubDate><description>{esc(ds)}</description></item>\n' for p, t, ds, _, d in feed_items) + "</channel></rss>\n")
open(OUT + "/atom.xml", "w", encoding="utf8").write('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
  f'<title>{NAME}</title><subtitle>Learn Linux, DevOps and cybersecurity with hands-on labs.</subtitle><link href="{SITE}/atom.xml" rel="self"/><link href="{SITE}/"/><id>{SITE}/</id><updated>{TODAY}T08:00:00Z</updated><icon>{SITE}/favicon.png</icon><logo>{SITE}/assets/logo-256.png</logo><author><name>Enjhine</name></author>\n' +
  "".join(f'<entry><title>{esc(t)}</title><link href="{abs_(p)}"/><id>{abs_(p)}</id><updated>{d}T08:00:00Z</updated><summary>{esc(ds)}</summary></entry>\n' for p, t, ds, _, d in feed_items) + "</feed>\n")
json.dump({"name": "Enjhine Learn", "short_name": "Enjhine", "description": "Learn Linux, DevOps and cybersecurity with hands-on labs.", "id": "/", "start_url": "/", "scope": "/", "display": "standalone", "lang": "en", "theme_color": "#0a3a82", "background_color": "#070d1a",
  "icons": [{"src": "/assets/android-chrome-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/android-chrome-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "/assets/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
  open(OUT + "/site.webmanifest", "w"), indent=2)
open(OUT + "/_headers", "w").write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/site.webmanifest\n  Content-Type: application/manifest+json\n")
open(OUT + "/.htaccess", "w").write("DirectoryIndex index.html\nErrorDocument 404 /404.html\nOptions -Indexes\nAddType application/manifest+json .webmanifest\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json application/xml image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/png \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")
for f in os.listdir(OUT): pass
print("pages:", len(PAGES), "index:", len(INDEX))
