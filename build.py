#!/usr/bin/env python3
"""Sunny Sprouts static site builder (Python 3, standard library only).

    python3 build.py            -> builds the site into ./dist

Edit content in ./content/*.json and the page copy below, then rebuild.
Upload the contents of ./dist to any static host (Netlify, Vercel, Cloudflare Pages, cPanel…).
"""
import json, os, shutil, datetime, html as H, math, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
SITE = json.load(open(os.path.join(ROOT, "content/site.json"), encoding="utf-8"))
WS = json.load(open(os.path.join(ROOT, "content/workshops.json"), encoding="utf-8"))
LP = json.load(open(os.path.join(ROOT, "content/landing.json"), encoding="utf-8"))
URL = SITE["siteUrl"].rstrip("/")
TODAY = datetime.date.today().isoformat()
WORKSHOPS = WS["workshops"]
BY_CODE = {w["code"]: w for w in WORKSHOPS}
CATS = {c["id"]: c["name"] for c in WS["categories"]}
PILLARS = WS["pillars"]
e = H.escape

PAGES = []  # (path, priority) for sitemap

def ver(rel):
    """Content fingerprint so browsers fetch new CSS/JS after every change."""
    return hashlib.md5(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()[:10]

# --------------------------------------------------------------------------------------------
# icons (stroke icons drawn for this site)
# --------------------------------------------------------------------------------------------
def ic(name, cls=""):
    p = {
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.6-3.4 3-5.4 6-5.4s5.4 2 6 5.4"/><path d="M16 5.2a3 3 0 0 1 0 5.6M18 14.8c1.6.8 2.7 2.6 3 5.2"/>',
        "child": '<circle cx="12" cy="6" r="2.6"/><path d="M8 21l1.2-6.5L7 11.5 9.6 9h4.8l2.6 2.5-2.2 3L16 21"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.7 3.8 5.7 3.8 9S14.6 18.3 12 21c-2.6-2.7-3.8-5.7-3.8-9S9.4 5.7 12 3z"/>',
        "screen": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
        "leaf": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14z"/><path d="M5 19l7-7"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
        "eye": '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
        "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
        "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
        "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.6A8 8 0 1 1 21 12z"/>',
        "shield": '<path d="M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
        "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/>',
        "puzzle": '<path d="M9 3h6v3a2 2 0 1 0 4 0h2v6h-3a2 2 0 1 0 0 4h3v5h-6v-3a2 2 0 1 0-4 0v3H3v-6h3a2 2 0 1 0 0-4H3V3z"/>',
        "photo": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-8 8"/>',
        "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.2 4.2-6.5 8-6.5s7 2.3 8 6.5"/>',
        "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
        "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
        "map": '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    }[name]
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'

LEAF = "M0 0 C -14 -12 -14 -34 0 -46 C 14 -34 14 -12 0 0 Z"
FOREST, SAGE, IVORY, SUN = "#23483D", "#A8B99C", "#F8F5EC", "#EBC66A"

def sunrise_mark(cx=60, cy=70, s=.56, line=(40, 80, 73, 2.2), sun=(49.5, 70.5, 73, 10.5)):
    out = []
    for ang, col in zip([-72, -36, 0, 36, 72], [SAGE, IVORY, IVORY, IVORY, SAGE]):
        out.append(f'<path d="{LEAF}" fill="{col}" transform="translate({cx} {cy}) rotate({ang}) scale({s})"/>')
    out.append(f'<path d="M{sun[0]} {sun[2]} A{sun[3]} {sun[3]} 0 0 1 {sun[1]} {sun[2]} Z" fill="{SUN}"/>')
    out.append(f'<line x1="{line[0]}" y1="{line[2]}" x2="{line[1]}" y2="{line[2]}" stroke="{IVORY}" stroke-width="{line[3]}" stroke-linecap="round"/>')
    return "".join(out)

def stamp(uid, cls=""):
    """The Academy Stamp: rotating ring text around a steady sunrise seal."""
    return (f'<svg class="stamp {cls}" viewBox="0 0 120 120" role="img" aria-label="Sunny Sprouts seal: Empowering Educators, Nurturing Children">'
            f'<defs><path id="ring-{uid}" d="M60,60 m-47,0 a47,47 0 1,1 94,0 a47,47 0 1,1 -94,0"/></defs>'
            f'<circle class="stamp-bg" cx="60" cy="60" r="59"/>'
            f'<circle cx="60" cy="60" r="57" fill="none" stroke="{FOREST}" stroke-width="1.6"/>'
            f'<g class="ring"><text><textPath href="#ring-{uid}" textLength="288" lengthAdjust="spacing">SUNNY SPROUTS • EMPOWERING EDUCATORS • NURTURING CHILDREN •</textPath></text></g>'
            f'<circle cx="60" cy="60" r="38" fill="{FOREST}"/>{sunrise_mark()}</svg>')

def leafmark(color="var(--forest)"):
    return f'<svg class="leafmark" viewBox="-30 -50 60 56" aria-hidden="true"><path d="{LEAF}" fill="{color}"/></svg>'

def ph(label, note="", cls="landscape", src="", alt=""):
    """Image placeholder. Pass src to show the real photo once uploaded."""
    img = f'<img src="{e(src)}" alt="{e(alt or label)}" loading="lazy" decoding="async">' if src else ""
    return (f'<figure class="ph {cls}" data-placeholder="{e(label)}">{img}<figcaption class="ph-label">{ic("photo")}'
            f'<strong>{e(label)}</strong>{e(note)}</figcaption></figure>')

# Rendered loose-parts imagery (see _art/scenes.py). name -> (width, height, smaller widths)
ART = {
    "pillar-social": (900, 640, ()), "pillar-emotional": (900, 640, ()), "pillar-communication": (900, 640, ()),
    "pillar-independence": (900, 640, ()), "pillar-play": (900, 640, ()),
    "lp-social": (1000, 1150, (600,)), "lp-emotional": (1000, 1150, (600,)), "lp-attachment": (1000, 1150, (600,)),
    "article-coregulation": (1400, 800, (700,)), "about-path": (1600, 640, (800,)), "consultancy-stages": (1600, 560, (800,)),
    "philosophy-belonging": (900, 560, ()), "philosophy-being": (900, 560, ()), "philosophy-becoming": (900, 560, ()),
    "sunrise-bg": (1600, 960, (800,)),
}

def art_img(name, alt="", sizes="100vw", eager=False, cls=""):
    w, h, smaller = ART[name]
    base = f"/assets/img/art/{name}"
    srcset = ", ".join([f"{base}-{x}.webp {x}w" for x in smaller] + [f"{base}.webp {w}w"]) if smaller else ""
    ss = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="{base}.webp"{ss} width="{w}" height="{h}" alt="{e(alt)}" {load} decoding="async">'

def art(name, alt, cls="", sizes="100vw", eager=False, caption=""):
    """A rendered flat-lay image with the animated dappled-light overlay."""
    cap = f'<figcaption>{caption}</figcaption>' if caption else ""
    return f'<figure class="art {cls}">{art_img(name, alt, sizes, eager)}<span class="dapple" aria-hidden="true"></span>{cap}</figure>'

def sunrise_assembly():
    """Home: the Sunrise Seal assembles from scattered loose parts as the visitor scrolls."""
    m = json.load(open(os.path.join(ROOT, "assets/img/art/sunrise.json"), encoding="utf-8"))
    import random
    r = random.Random(7)
    parts = sorted(m["parts"], key=lambda p: p["z"])
    order = {"peb": 0, "lea": 1, "sun": 2}
    out = []
    for p in parts:
        kind = order[os.path.basename(p["src"])[8:11]]
        sx, sy = r.uniform(8, 92), r.uniform(12, 88)
        d = (0.0 if kind == 0 else 0.14 if kind == 1 else 0.34) + r.uniform(0, 0.12)
        out.append(f'<img class="part" src="{p["src"]}" alt="" loading="lazy" decoding="async" style="left:{p["x"]:.2f}%;top:{p["y"]:.2f}%;width:{p["w"]:.2f}%;z-index:{p["z"]}" '
                   f'data-dx="{sx - p["x"]:.1f}" data-dy="{sy - p["y"]:.1f}" data-r="{r.uniform(-170, 170):.0f}" data-d="{d:.2f}">')
    return (f'<div class="assemble" data-assemble role="img" aria-label="Loose parts on linen: wooden leaves, a painted wooden sun and a line of river pebbles coming together to form the Sunny Sprouts sunrise seal.">'
            f'{art_img("sunrise-bg", "", "(max-width: 900px) 100vw, 1200px", cls="assemble-bg")}{"".join(out)}<span class="dapple" aria-hidden="true"></span>'
            f'<span class="assemble-hint glass" aria-hidden="true">Keep scrolling</span></div>')

def btn(text, href, kind="", icon=True, attrs=""):
    k = f" btn--{kind}" if kind else ""
    return f'<a class="btn{k}" href="{href}" {attrs}>{text}{" " + ic("arrow") if icon else ""}</a>'

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

ORG = {
    "@type": "EducationalOrganization", "@id": URL + "/#org", "name": SITE["name"], "url": URL + "/",
    "logo": URL + "/assets/img/logo-512.png", "slogan": SITE["tagline"],
    "description": "Australian-inspired early childhood professional development, educator coaching and school consultancy for preschools and kindergartens serving children aged 3–6.",
    "areaServed": ["IN", "AU", "GB", "US"],
    "knowsAbout": ["early childhood education", "preschool teacher training", "co-regulation", "social development", "attachment", "play-based learning", "inclusive education"],
}
if SITE.get("email"): ORG["email"] = SITE["email"]
if SITE.get("phone"): ORG["telephone"] = SITE["phone"]
same = [SITE[k] for k in ("linkedin", "instagram") if SITE.get(k)]
if same: ORG["sameAs"] = same

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": URL + p} for i, (n, p) in enumerate(items)]}

def crumbs_html(items):
    li = "".join(f'<li><a href="{p}">{e(n)}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{e(n)}</li>' for i, (n, p) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{li}</ol></nav>'

# --------------------------------------------------------------------------------------------
# layout
# --------------------------------------------------------------------------------------------
NAV = [("Workshops", "/professional-development/"), ("School Consultancy", "/school-consultancy/"),
       ("About", "/about/"), ("Philosophy", "/our-philosophy/"), ("Resources", "/resources/")]

def header(active):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if active and h.startswith(active) else ""}>{n}</a>' for n, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap"><div class="bar">
  <a class="brand" href="/" aria-label="Sunny Sprouts home"><img src="/assets/img/logo-icon.svg" alt="" width="44" height="44"><span class="name">Sunny Sprouts<small>Early childhood PD &amp; consultancy</small></span></a>
  <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
  <nav class="nav" id="site-nav" aria-label="Main">{links}<a class="btn" href="/contact/">Request a consultation</a></nav>
</div></div></header>'''

def footer():
    contact = []
    if SITE.get("email"): contact.append(f'<li><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></li>')
    if SITE.get("whatsapp"): contact.append(f'<li><a href="https://wa.me/{"".join(c for c in SITE["whatsapp"] if c.isdigit())}" rel="noopener" target="_blank">WhatsApp</a></li>')
    contact.append('<li><a href="/contact/">Enquiry form</a></li><li><a href="#" data-open-chat>Chat with our helper</a></li>')
    social = "".join(f'<li><a href="{e(SITE[k])}" rel="noopener" target="_blank">{k.title()}</a></li>' for k in ("linkedin", "instagram") if SITE.get(k))
    return f'''<footer class="site-footer"><div class="wrap"><div class="footer-card glass">
  <div class="footer-top">
    <div class="footer-brand">
      <a class="brand" href="/" aria-label="Sunny Sprouts home"><img src="/assets/img/logo-icon.svg" alt="" width="44" height="44" loading="lazy"><span class="name">Sunny Sprouts<small>{e(SITE["tagline"])}</small></span></a>
      <p>Australian-inspired professional development, educator coaching and school consultancy for early learning communities in India and around the world.</p>
      <div class="footer-mini-stamp">{stamp("foot")}<span>Practice informed by research, grounded in real classrooms.</span></div>
    </div>
    <div class="footer-cols">
      <div><h2>Explore</h2><ul><li><a href="/">Home</a></li><li><a href="/about/">About us</a></li><li><a href="/our-philosophy/">Our philosophy</a></li><li><a href="/resources/">Knowledge Hub</a></li></ul></div>
      <div><h2>Workshops</h2><ul><li><a href="/professional-development/">All 20 workshops</a></li>{"".join(f'<li><a href="/professional-development/{w["slug"]}/">{w["code"]} {e(short_title(w))}</a></li>' for w in WORKSHOPS if w.get("slug"))}</ul></div>
      <div><h2>Schools</h2><ul><li><a href="/school-consultancy/">School consultancy</a></li><li><a href="/school-consultancy/#packages">Packages</a></li><li><a href="/contact/?package=Custom%20consultancy#enquiry">Request a quote</a></li>{"".join(contact)}{social}</ul></div>
      <div><h2>Legal</h2><ul><li><a href="/privacy-policy/">Privacy policy</a></li><li><a href="/terms/">Terms &amp; conditions</a></li><li><a href="/educational-disclaimer/">Educational disclaimer</a></li><li><a href="#" data-open-consent>Cookie settings</a></li></ul></div>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© <span data-year>{datetime.date.today().year}</span> Sunny Sprouts. All rights reserved.</span>
    <span>Informed by EYLF V2.0, VEYLDF, NCF-FS, EYFS and DAP. Not endorsed by or affiliated with their publishers. Images are illustrative.</span>
  </div>
</div></div></footer>
<div class="consent-banner glass" role="dialog" aria-label="Cookie preferences">
  <p>We’d like to use cookies to measure our advertising and improve this site. Essential features work without them. See our <a href="/privacy-policy/#cookies">Privacy Policy</a>.</p>
  <div class="btn-row"><button class="btn btn--sm" data-consent="yes" type="button">Accept</button><button class="btn btn--ghost btn--sm" data-consent="no" type="button">Decline</button></div>
</div>'''

def short_title(w):
    return {"PD01": "Social development", "PD02": "Co-regulation", "PD03": "Attachment"}.get(w["code"], w["title"])

def page(path, title, desc, body, active="", schema=None, extra_body_attrs="", noindex=False, og_type="website", priority="0.7"):
    canonical = URL + path
    schemas = "".join(ld(s) for s in (schema or []))
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    cfg = {"email": SITE.get("email", ""), "whatsapp": SITE.get("whatsapp", ""), "formEndpoint": SITE.get("formEndpoint", ""),
           "metaPixelId": SITE.get("metaPixelId", ""), "analytics": False}
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
{robots}
<meta name="theme-color" content="#23483D">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Sunny Sprouts">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{URL}/assets/img/og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Sunny Sprouts: Empowering Educators. Nurturing Children.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/logo-icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Playfair+Display:ital,wght@0,500;0,600;1,500;1,600&display=swap">
<link rel="stylesheet" href="/assets/css/site.css?v={ver("assets/css/site.css")}">
<script>document.documentElement.classList.add('js');window.SS_CONFIG={json.dumps(cfg)};</script>
{schemas}
</head>
<body {extra_body_attrs}>
{header(active)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/site.js?v={ver("assets/js/site.js")}" defer></script>
<script src="/assets/js/chatbot.js?v={ver("assets/js/chatbot.js")}" defer></script>
</body>
</html>
'''
    out = os.path.join(DIST, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(DIST, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if not noindex: PAGES.append((path, priority))

# --------------------------------------------------------------------------------------------
# shared blocks
# --------------------------------------------------------------------------------------------
ROLE_OPTS = ["Owner / director", "Principal / head of school", "Educational leader / coordinator", "Educator / teacher", "Other"]
COUNTRY_OPTS = ["India", "Australia", "United Kingdom", "United States", "Other"]
TEAM_OPTS = ["1–5", "6–15", "16–40", "41–100", "100+"]

def opts(items, placeholder="Select…", selected=""):
    o = f'<option value="">{placeholder}</option>' if placeholder else ""
    return o + "".join(f'<option{" selected" if i == selected else ""}>{e(i)}</option>' for i in items)

def enquiry_form(kind, workshop=None, compact=False):
    """kind is used for tracking ('workshop', 'consultation', 'contact')."""
    fid = f"f-{kind}"
    ws_field = (f'<input type="hidden" name="workshop_interest" value="{e(workshop["code"] + " " + workshop["title"])}">' if workshop else "")
    fmt = "".join(f'<label><input type="radio" name="delivery" value="{v}"{" required" if i == 0 else ""}> {v}</label>' for i, v in enumerate(["Online", "In person", "Hybrid", "Not sure yet"]))
    full = ""
    if not compact:
        ages = "".join(f'<label><input type="checkbox" name="age_groups" value="{v}"> {v}</label>' for v in ["Under 3", "3–4 years", "4–5 years", "5–6 years"])
        wsc = "".join(f'<label><input type="checkbox" name="workshops" value="{w["code"]}"> {w["code"]} {e(short_title(w))}</label>' for w in WORKSHOPS if w.get("slug"))
        wsc += '<label><input type="checkbox" name="workshops" value="Other"> Other workshops</label>'
        pk = opts(["Single workshop", "Educator development program", "School transformation partnership", "Custom consultancy", "Not sure yet"], "Select a package (optional)")
        full = f'''
      <div class="field full"><fieldset><legend>Age groups at your school <span class="opt">(optional)</span></legend><div class="checks">{ages}</div></fieldset></div>
      <div class="field full"><fieldset><legend>Workshops you’re interested in <span class="opt">(optional)</span></legend><div class="checks">{wsc}</div></fieldset></div>
      <div class="field"><label for="{fid}-package">Package</label><select id="{fid}-package" name="package">{pk}</select></div>
      <div class="field"><label for="{fid}-city">City / state</label><input id="{fid}-city" name="city" autocomplete="address-level2"></div>
      <div class="field full"><label for="{fid}-challenges">Current challenges or goals <span class="opt">(optional)</span></label><textarea id="{fid}-challenges" name="challenges" placeholder="For example: transitions are difficult, new educators need support with behaviour…"></textarea></div>'''
    return f'''<form class="form-card glass" data-enquiry="{kind}" novalidate>
  <div class="form-grid">
    <div class="field"><label for="{fid}-name">Your name</label><input id="{fid}-name" name="name" autocomplete="name" required></div>
    <div class="field"><label for="{fid}-role">Your role</label><select id="{fid}-role" name="role" required>{opts(ROLE_OPTS)}</select></div>
    <div class="field"><label for="{fid}-school">School or organisation</label><input id="{fid}-school" name="school" autocomplete="organization" required></div>
    <div class="field"><label for="{fid}-country">Country</label><select id="{fid}-country" name="country" required>{opts(COUNTRY_OPTS)}</select></div>
    <div class="field"><label for="{fid}-email">Email</label><input id="{fid}-email" type="email" name="email" autocomplete="email" required></div>
    <div class="field"><label for="{fid}-phone">Phone / WhatsApp <span class="opt">(optional)</span></label><input id="{fid}-phone" type="tel" name="phone" autocomplete="tel"></div>
    <div class="field"><label for="{fid}-team">Number of educators</label><select id="{fid}-team" name="educators" required>{opts(TEAM_OPTS)}</select></div>
    <div class="field full"><fieldset><legend>Preferred delivery</legend><div class="checks">{fmt}</div></fieldset></div>
    {full}
    <div class="field full"><label for="{fid}-msg">Anything else we should know? <span class="opt">(optional)</span></label><textarea id="{fid}-msg" name="message" placeholder="Please don’t include children’s names or personal details."></textarea></div>
    {ws_field}
    <div class="hp" aria-hidden="true"><label>Leave this empty <input name="company_website" tabindex="-1" autocomplete="off"></label></div>
    <label class="consent full"><input type="checkbox" name="consent" value="yes" required> <span>I agree to Sunny Sprouts storing these details to respond to my enquiry, as described in the <a href="/privacy-policy/">Privacy Policy</a>.</span></label>
    <div class="full btn-row"><button class="btn" type="submit">{"Request this workshop" if workshop else "Send my enquiry"} {ic("arrow")}</button><span class="form-note">We reply within {e(SITE["responseTime"])}. No spam, ever.</span></div>
  </div>
  <div class="form-status" role="status" aria-live="polite"></div>
</form>'''

def ws_card(w, reveal=0):
    facts = f'<div class="facts"><span>{ic("clock")} 60–90 min</span><span>{ic("child")} Ages 3–6</span><span>{ic("screen")} Online · in person</span></div>'
    if w.get("slug"):
        foot = f'<div class="foot"><span class="chip sun">Featured</span><a class="more" href="/professional-development/{w["slug"]}/">View workshop {ic("arrow")}</a></div>'
    else:
        foot = f'<div class="foot"><span class="chip soon">Coming soon</span><a class="more" href="/contact/?workshop={w["code"]}#enquiry">Register interest {ic("arrow")}</a></div>'
    pills = " ".join(w["pillars"])
    search = e((w["code"] + " " + w["title"] + " " + w["short"] + " " + CATS[w["category"]]).lower())
    return (f'<article class="ws-item card glass ws-card" data-reveal data-reveal-delay="{reveal}" data-category="{w["category"]}" data-pillars="{pills}" data-status="{w["status"]}" data-search="{search}">'
            f'<span class="code">{w["code"]}</span><h3>{e(w["title"])}</h3><p>{e(w["short"])}</p>{facts}{foot}</article>')

def cta_band(title="Better teaching. Meaningful learning. Thriving children.", text="Tell us about your school and your team. We’ll come back with a thoughtful, tailored proposal, never a one-size-fits-all package."):
    return f'''<section class="section--tight"><div class="wrap"><div class="cta-band" data-reveal>
  <div class="sunglow" aria-hidden="true"></div>
  <span class="glass-chip">{ic("sun")} Free, no-obligation conversation</span>
  <h2>{title}</h2><p>{text}</p>
  <div class="btn-row">{btn("Request a consultation", "/contact/", "sun")}<a class="btn btn--ghost" style="--fg:var(--ivory);--bg:rgba(255,255,255,.08);border-color:rgba(255,255,255,.3)" href="#" data-open-chat>Ask a quick question</a></div>
</div></div></section>'''

FRAMEWORK_NOTE = "We draw on these frameworks to keep our practice relevant. We are not endorsed by, accredited by, or affiliated with the bodies that publish them."

# --------------------------------------------------------------------------------------------
# HOME
# --------------------------------------------------------------------------------------------
def build_home():
    pillar_data = [
        {"name": "Social development", "line": "Friendships, participation and learning to play together.", "linkText": "PD01 Social Development", "href": "/professional-development/social-development-workshop/"},
        {"name": "Emotional development & wellbeing", "line": "Security, emotional literacy and co-regulation with a calm adult.", "linkText": "PD02 Co-regulation", "href": "/professional-development/emotional-regulation-co-regulation-workshop/"},
        {"name": "Communication development", "line": "Meaningful expression and understanding, in every language a child brings.", "linkText": "Communication workshops", "href": "/professional-development/?pillar=communication"},
        {"name": "Independence & child agency", "line": "Real choices, growing confidence and a say in their own learning.", "linkText": "Independence workshops", "href": "/professional-development/?pillar=independence"},
        {"name": "Play skills & children’s interests", "line": "Curiosity, exploration and interests that are noticed and extended.", "linkText": "Play workshops", "href": "/professional-development/?pillar=play"},
    ]
    labels = ["Social", "Emotional", "Communication", "Independence", "Play"]
    leaves = []
    LEAF5 = "M0 0 C -70 -60 -70 -170 0 -230 C 70 -170 70 -60 0 0 Z"
    for i, a in enumerate([-72, -36, 0, 36, 72]):
        rad = math.radians(a)
        tx, ty = 300 + 128 * math.sin(rad), 360 - 128 * math.cos(rad)
        rot = -90 if a == 0 else (a + 90 if a < 0 else a - 90)
        leaves.append(
            f'<g class="pillar" tabindex="0" role="button" aria-pressed="false" aria-label="{e(pillar_data[i]["name"])}">'
            f'<g class="pillar-unfold" style="animation-delay:{.5 + i * .11:.2f}s">'
            f'<path class="leaf" d="{LEAF5}" transform="translate(300 360) rotate({a})"/>'
            f'<text class="leaf-label" x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" dominant-baseline="middle" transform="rotate({rot} {tx:.1f} {ty:.1f})">{labels[i]}</text>'
            f'</g></g>')
    fan_svg = f'''<svg class="fan" viewBox="0 40 600 360" role="group" aria-label="The five pillars of Sunny Sprouts. Select a leaf to learn more.">
  <defs>
    <radialGradient id="sunG" cx="50%" cy="60%" r="60%"><stop offset="0" stop-color="#F3D58A"/><stop offset=".7" stop-color="#EBC66A"/><stop offset="1" stop-color="#E3B254"/></radialGradient>
    <radialGradient id="haloG"><stop offset=".55" stop-color="rgba(235,198,106,.35)"/><stop offset="1" stop-color="rgba(235,198,106,0)"/></radialGradient>
    <clipPath id="above"><rect x="0" y="0" width="600" height="360"/></clipPath>
  </defs>
  <g clip-path="url(#above)">
    <circle class="halo" cx="300" cy="360" r="285" fill="url(#haloG)"/>
    <circle class="sun-disc" cx="300" cy="360" r="172" fill="url(#sunG)"/>
  </g>
  {"".join(leaves)}
  <line x1="36" y1="360" x2="564" y2="360" stroke="#23483D" stroke-width="3" stroke-linecap="round"/>
  <line x1="120" y1="374" x2="480" y2="374" stroke="#A8B99C" stroke-width="2" stroke-linecap="round" stroke-dasharray="2 9"/>
</svg>'''
    dots = "".join(f'<button type="button" aria-label="Show {e(p["name"])}"></button>' for p in pillar_data)
    pillars_bento = ""
    tile_text = [
        ("Social development", "Friendships, cooperation and the confidence to join in. Children learn to be part of a group while staying themselves.", "social"),
        ("Emotional development & wellbeing", "Security, emotional literacy and co-regulation, so children can name feelings and find their way back to calm.", "emotional"),
        ("Communication", "Meaningful expression and understanding, honouring home languages and every way a child communicates.", "communication"),
        ("Independence & agency", "Choices, self-help skills and a genuine say in what and how they learn.", "independence"),
        ("Play & interests", "Curiosity, exploration and interests that are noticed, valued and extended.", "play"),
    ]
    tile_alt = ["A circle of river stones with a gap, and a wool ball joining in", "A small wool ball resting against a large, calm stone on a wood slice",
                "Wooden rings rippling out from a single wool ball", "Stepping stones growing larger, leading towards a sunflower-yellow ball",
                "A playful scatter of rings, wool balls, stones and wooden shapes"]
    for i, (t, d, pid) in enumerate(tile_text):
        pillars_bento += (f'<a class="card glass pillar-tile" href="/professional-development/?pillar={pid}" data-reveal data-reveal-delay="{i % 3}">'
                          f'<figure class="art tile-art">{art_img("pillar-" + pid, tile_alt[i], "(max-width: 860px) 100vw, 600px")}<span class="dapple" aria-hidden="true"></span></figure>'
                          f'<span class="n">0{i+1}</span><h3>{t}</h3><p>{d}</p><span class="more">Related workshops {ic("arrow")}</span></a>')
    services = [
        ("book", "", "Professional development workshops", "Focused 60–90 minute sessions on the topics that matter most in early childhood classrooms."),
        ("users", "sun", "Educator coaching", "One-to-one and small-group coaching that helps new ideas become everyday habits."),
        ("eye", "sage", "Classroom observation", "Respectful observation, with permission, to understand practice as it really happens."),
        ("compass", "terra", "Curriculum support", "Responsive planning and learning environments built around children’s interests."),
        ("puzzle", "", "Inclusion support", "Practical, neurodiversity-affirming strategies so every child can take part."),
        ("spark", "sun", "School improvement", "Quality improvement plans with clear priorities, feedback and reflection built in."),
    ]
    svc = "".join(f'<article class="card glass" data-reveal data-reveal-delay="{i % 3}"><div class="icon-badge {c}">{ic(icn)}</div><h3>{t}</h3><p>{d}</p></article>' for i, (icn, c, t, d) in enumerate(services))
    feat = "".join(ws_card(w, i) for i, w in enumerate(x for x in WORKSHOPS if x.get("slug")))
    steps = [("Understand your school", "We listen first: your children, your team, your community and your context."),
             ("Identify priorities", "Together we agree on the two or three changes that will make the biggest difference."),
             ("Deliver professional learning", "Interactive workshops that model the practice we hope to see with children."),
             ("Support implementation", "Coaching, observation and practical tools that carry learning into classrooms."),
             ("Reflect and improve", "We review what changed, celebrate progress and plan the next step.")]
    path = "".join(f'<li class="step" data-reveal data-reveal-delay="{i % 3}"><div class="dot glass">{i+1}</div><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    f1, f2 = SITE["founders"][0], SITE["founders"][1]
    founders = "".join(
        f'<figure class="founder" data-reveal data-reveal-delay="{i}">{ph("Founder photo " + str(i+1), "Image to be uploaded", "portrait", f.get("photo", ""), f["name"])}'
        f'<figcaption><strong>{e(f["name"])}</strong><span>{e(f["role"])}</span></figcaption></figure>' for i, f in enumerate([f1, f2]))
    commitments = ["Child safety, always first", "Inclusion and neurodiversity-affirming practice", "Cultural responsiveness", "Trauma-informed practice", "Intentional teaching", "Critical reflection"]
    articles = [
        ("Emotional regulation begins with co-regulation", "Why young children borrow calm from adults, and four everyday ways to offer it.", "/resources/co-regulation-in-early-childhood/", "Emotional wellbeing", True),
        ("Understanding behaviour as communication", "What children might be telling us, and how to respond to the need behind the behaviour.", "", "Child development", False),
        ("How loose parts transform children’s play", "Open-ended materials that invite creativity, problem-solving and collaboration.", "", "Play", False),
    ]
    soon_chip = '<span class="chip soon">Coming soon</span>'
    arts = "".join(
        (f'<a class="card glass" href="{h}" data-reveal data-reveal-delay="{i}">' if live else f'<article class="card glass" data-reveal data-reveal-delay="{i}">') +
        (f'<figure class="art card-art">{art_img("article-coregulation", "", "(max-width: 860px) 100vw, 420px")}</figure>' if live else "") +
        f'<div class="chips" style="margin-bottom:14px"><span class="chip">{c}</span>{"" if live else soon_chip}</div><h3>{t}</h3><p>{d}</p>' +
        (f'<span class="more">Read the article {ic("arrow")}</span></a>' if live else '</article>') for i, (t, d, h, c, live) in enumerate(articles))

    body = f'''
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <div>
      <div class="audience-toggle glass" role="group" aria-label="Choose your view">
        <button type="button" aria-pressed="true" data-lead="Australian-inspired professional development, educator coaching and school consultancy that helps your whole team turn child development knowledge into everyday practice." data-cta="Request a school consultation" data-href="/contact/">For school leaders</button>
        <button type="button" aria-pressed="false" data-lead="Practical, research-informed workshops that help you understand how children aged 3–6 grow, and what to do differently on Monday morning." data-cta="Explore professional development" data-href="/professional-development/">For educators</button>
      </div>
      <h1 id="hero-title">Transforming early childhood education, <span class="underline-draw">one educator<svg viewBox="0 0 300 20" preserveAspectRatio="none" aria-hidden="true"><path d="M4 14 C 70 4, 150 4, 296 10"/></svg></span> at a time.</h1>
      <p class="lead" id="hero-lead">Australian-inspired professional development, educator coaching and school consultancy that helps your whole team turn child development knowledge into everyday practice.</p>
      <div class="btn-row"><a class="btn" id="hero-cta" href="/contact/">Request a school consultation {ic("arrow")}</a>{btn("Explore professional development", "/professional-development/", "ghost")}</div>
      <div class="hero-meta"><span>{ic("child")} Focused on ages 3–6</span><span>{ic("screen")} Online, in person or hybrid</span><span>{ic("globe")} India · Australia · UK · US</span></div>
    </div>
    <div class="sunrise">
      {stamp("hero")}
      <div class="sunrise-stage">{fan_svg}</div>
      <div class="pillar-card glass" aria-live="polite">
        <span class="idx swap">01</span><h3 class="swap">Social development</h3><p class="swap">Friendships, participation and learning to play together.</p><a class="swap" href="/professional-development/social-development-workshop/">PD01 Social Development →</a>
      </div>
      <div class="pillar-dots">{dots}</div>
      <script type="application/json" id="pillar-data">{json.dumps(pillar_data, ensure_ascii=False)}</script>
    </div>
  </div>
</section>

<section class="section--tight" aria-label="Frameworks that inform our work"><div class="wrap">
  <div class="ribbon glass" data-reveal>
    <span class="label">Informed by</span>
    <ul><li>EYLF V2.0<small>Australia</small></li><li>VEYLDF<small>Victoria</small></li><li>NCF-FS<small>India</small></li><li>EYFS<small>England</small></li><li>DAP<small>United States</small></li></ul>
    <p class="note">{FRAMEWORK_NOTE}</p>
  </div>
</div></section>

<section class="section" aria-labelledby="purpose-t"><div class="wrap purpose">
  <div data-reveal><span class="eyebrow"><span class="num">01</span> Our purpose</span><h2 id="purpose-t">Meaningful change starts with the adults in the room.</h2></div>
  <div data-reveal data-reveal-delay="1">
    <p class="big-quote">Educators who understand how children develop, communicate and learn through play can change a child’s whole experience of school.</p>
    <p style="margin-top:28px" class="lead">Sunny Sprouts connects contemporary child development knowledge with practical classroom strategies: approaches that respect each child’s individuality and strengthen everyday teaching. We work alongside preschool owners, principals and educators, never above them.</p>
  </div>
</div></section>

<section class="section hand" aria-labelledby="hand-t" style="padding-top:0"><div class="wrap">
  <div class="section-head center" data-reveal><span class="eyebrow">Made by hand</span><h2 id="hand-t">Small pieces, carefully placed.</h2><p class="lead" style="margin-inline:auto">That’s how children grow, and how teaching changes too: one small, intentional shift at a time.</p></div>
  {sunrise_assembly()}
</div></section>

<section class="section" id="pillars" aria-labelledby="pillars-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">02</span> Five pillars</span><h2 id="pillars-t">Five pillars of early development, one connected practice.</h2><p class="lead">Every workshop and every school partnership is built around the five areas that shape a child’s early years.</p></div>
  <div class="bento">{pillars_bento}</div>
</div></section>

<section class="section" aria-labelledby="what-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">03</span> What we do</span><h2 id="what-t">Professional learning that doesn’t stop when the workshop ends.</h2></div>
  <div class="grid g3">{svc}</div>
</div></section>

<section class="section" aria-labelledby="feat-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:20px;max-width:none">
    <div style="max-width:640px"><span class="eyebrow"><span class="num">04</span> Featured professional development</span><h2 id="feat-t">Start with the relationships that everything else is built on.</h2></div>
    {btn("See all 20 workshops", "/professional-development/", "ghost")}
  </div>
  <div class="grid g3">{feat}</div>
</div></section>

<section class="section" id="how" aria-labelledby="how-t" style="padding-top:0"><div class="wrap">
  <div class="section-head center" data-reveal><span class="eyebrow"><span class="num">05</span> How we work</span><h2 id="how-t">A partnership in five steps.</h2><p class="lead" style="margin-inline:auto">Change that lasts is built with your team, not delivered to it.</p></div>
  <ol class="path" style="list-style:none;padding:0;margin:0">{path}</ol>
</div></section>

<section class="section" aria-labelledby="founders-t" style="padding-top:0"><div class="wrap">
  <div class="grid g2" style="align-items:center;gap:clamp(28px,5vw,72px)">
    <div class="founders">{founders}</div>
    <div data-reveal><span class="eyebrow"><span class="num">06</span> Who we are</span><h2 id="founders-t">Founded by educators, for educators.</h2>
      <p class="lead">Our founders bring Australian early childhood teaching experience, including a Graduate Diploma in Early Childhood Education from Victoria University, and a deep respect for India’s early learning community.</p>
      <p>We know what a busy morning in a preschool feels like. That’s why our workshops are practical, our language is plain, and our advice always starts from what your team is already doing well.</p>
      {btn("Meet the founders", "/about/", "ghost")}
    </div>
  </div>
  <div class="promise glass" style="margin-top:clamp(40px,6vw,80px)" data-reveal>
    {stamp("promise")}
    <div><span class="eyebrow">Our commitments</span><h3 style="font-size:1.7rem">Every session, every school, every time.</h3><ul>{"".join(f"<li>{c}</li>" for c in commitments)}</ul></div>
  </div>
</div></section>

<section class="section" aria-labelledby="hub-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:20px;max-width:none">
    <div style="max-width:640px"><span class="eyebrow"><span class="num">07</span> Knowledge Hub</span><h2 id="hub-t">Practical reading for busy educators.</h2></div>
    {btn("Visit the Knowledge Hub", "/resources/", "ghost")}
  </div>
  <div class="grid g3">{arts}</div>
</div></section>
{cta_band()}'''
    page("/", "Early Childhood Professional Development & Preschool Consultancy | Sunny Sprouts",
         "Australian-inspired professional development, educator coaching and school consultancy for preschools. Practical workshops for educators of children aged 3–6.",
         body, schema=[{"@context": "https://schema.org", **ORG}, {"@context": "https://schema.org", "@type": "WebSite", "name": "Sunny Sprouts", "url": URL + "/", "publisher": {"@id": URL + "/#org"}}],
         extra_body_attrs='data-page="home"', priority="1.0")

# --------------------------------------------------------------------------------------------
# WORKSHOP LANDING PAGES
# --------------------------------------------------------------------------------------------
COMMON_FAQ = [
    ("Who is this workshop for?", "Educators, room leaders, educational leaders, principals and owners of early learning settings for children aged 3–6. Leaders often join alongside their team so the whole school shares one approach."),
    ("Can it be tailored to our school and curriculum?", "Yes. We adapt examples and activities to your setting, whether your program is play-based, Montessori-inspired, Reggio-inspired or theme-based, and to your local framework."),
    ("How does online delivery work?", "Sessions are live and interactive, not pre-recorded. We schedule at a time that suits your team’s time zone and use breakout activities so everyone practises, not just listens."),
    ("How many educators can take part?", "Tell us your team size and we’ll recommend the best format. Smaller groups allow more hands-on practice; larger teams can be split across sessions."),
    ("What happens after we enquire?", f"We reply within {SITE['responseTime']} with a few questions about your school, then send a tailored proposal covering format, timing and investment. There’s no obligation."),
    ("Is this an accredited qualification?", "No. This is professional development, not a formal qualification. It’s designed to strengthen everyday practice. If you need participation records, let us know and we’ll confirm what we can provide."),
]

LP_ART = {
    "PD01": ("lp-social", "A circle of river stones with three wool balls playing inside, and a gap where a fourth ball is joining in"),
    "PD02": ("lp-emotional", "A small wool ball resting against a large, calm stone, surrounded by gentle ripples of pebbles"),
    "PD03": ("lp-attachment", "A wool ball safe inside a wooden ring, with a loop of pebbles heading out to explore and coming back"),
}

def build_landing(slug):
    c = LP[slug]; w = BY_CODE[c["code"]]
    path = f"/professional-development/{slug}/"
    f1 = SITE["founders"][0]
    tabs = c["frameworks"]; order = ["in", "au", "uk", "us"]; names = {"in": "India", "au": "Australia", "uk": "UK", "us": "US"}
    tablist = "".join(f'<button role="tab" id="tab-{k}" data-country="{k}" aria-controls="panel-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{names[k]}</button>' for i, k in enumerate(order))
    panels = "".join(f'<div class="tabpanel" role="tabpanel" id="panel-{k}" aria-labelledby="tab-{k}"{"" if i == 0 else " hidden"}><h3>{e(tabs[k][0])}</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in tabs[k][1])}</ul><p class="src">{FRAMEWORK_NOTE}</p></div>' for i, k in enumerate(order))
    moments = "".join(f'<blockquote class="card glass moment" data-reveal data-reveal-delay="{i}"><p>{e(m)}</p></blockquote>' for i, m in enumerate(c["moments"]))
    outcomes = "".join(f'<li class="glass" data-reveal data-reveal-delay="{i % 2}">{e(o)}</li>' for i, o in enumerate(c["outcomes"]))
    shifts = "".join(f'<div class="shift glass" data-reveal data-reveal-delay="{i}"><div class="from"><h4>Instead of</h4><p>{e(a)}</p></div><div class="arrow">{ic("arrow")}</div><div class="to"><h4>Try</h4><p>{e(b)}</p></div></div>' for i, (a, b) in enumerate(c["shifts"]))
    flow = "".join(f'<li><span class="t">{t} min</span><div><h3>{e(h)}</h3><p>{e(d)}</p></div></li>' for t, h, d in c["flow"])
    faqs = COMMON_FAQ[:4] + [tuple(c["faqExtra"])] + COMMON_FAQ[4:]
    faq = "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q, a in faqs)
    pairs = "".join(ws_card(BY_CODE[p], i) for i, p in enumerate(c["pairs"]))
    included = ["A live, interactive session (60–90 minutes)", "A take-home practice guide for every educator", "A reflection tool for your next team meeting", "The option to add follow-up coaching"]
    tiers = f'''
      <div class="tier glass card" data-reveal><span class="kicker">Start here</span><h3>Single workshop</h3><p>{e(w["title"])} for your whole team, with practical takeaway resources.</p><ul><li>One focused session</li><li>Take-home practice guide</li><li>Online, in person or hybrid</li></ul>{btn("Request this workshop", "#request", "ghost")}</div>
      <div class="tier glass card featured" data-reveal data-reveal-delay="1"><span class="kicker">Most impact</span><h3>Educator Development Program</h3><p>Combine this workshop with related topics, implementation guidance and follow-up reflection.</p><ul><li>Several connected workshops</li><li>Implementation support</li><li>Follow-up reflection session</li></ul>{btn("Ask about the program", "/contact/?package=Educator%20development%20program#enquiry", "sun")}</div>
      <div class="tier glass card" data-reveal data-reveal-delay="2"><span class="kicker">Whole school</span><h3>School Transformation Partnership</h3><p>Needs assessment, observation, coaching and curriculum support over time.</p><ul><li>Observation &amp; coaching</li><li>Curriculum support</li><li>Quality improvement plan</li></ul>{btn("Explore consultancy", "/school-consultancy/", "ghost")}</div>'''
    body = f'''
<section class="lp-hero page-hero" aria-labelledby="lp-title"><div class="wrap">
  <div>
    {crumbs_html([("Home", "/"), ("Professional Development", "/professional-development/"), (c["code"] + " " + short_title(w), path)])}
    <span class="eyebrow">{e(c["eyebrow"])}</span>
    <h1 id="lp-title">{e(c["h1"])}</h1>
    <p class="lead">{e(c["sub"])}</p>
    <dl class="facts-bar glass">
      <div><dt>Duration</dt><dd>60–90 minutes</dd></div>
      <div><dt>For</dt><dd>Educators &amp; leaders</dd></div>
      <div><dt>Children</dt><dd>Ages 3–6</dd></div>
      <div><dt>Format</dt><dd>Online · In person · Hybrid</dd></div>
    </dl>
    <div class="btn-row">{btn("Request this workshop", "#request")}<a class="btn btn--ghost" href="#learn">What you’ll learn</a></div>
    <p class="form-note" style="margin-top:14px">Tailored proposal within {e(SITE["responseTime"])} · No obligation</p>
  </div>
  <div class="lp-visual" data-hero-end>
    {stamp("lp")}
    {art(LP_ART[c["code"]][0], LP_ART[c["code"]][1], "lp-art", "(max-width: 900px) 92vw, 460px", eager=True)}
    <div class="float-card glass"><strong>{e(c["float"][0])}</strong>{e(c["float"][1])}</div>
  </div>
</div></section>

<section class="section" aria-labelledby="why-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">01</span> Why it matters</span><h2 id="why-t">{e(c["whyTitle"])}</h2><p class="lead">{e(c["whyIntro"])}</p></div>
  <div class="grid g3 moments">{moments}</div>
</div></section>

<section class="section" id="learn" aria-labelledby="learn-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">02</span> What educators will learn</span><h2 id="learn-t">By the end of the session, educators can…</h2></div>
  <ol class="outcomes">{outcomes}</ol>
</div></section>

<section class="section" aria-labelledby="monday-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">03</span> In the classroom</span><h2 id="monday-t">What changes on Monday morning.</h2><p class="lead">Small, specific shifts that educators can try straight away.</p></div>
  <div class="grid" style="gap:16px">{shifts}</div>
</div></section>

<section class="section" aria-labelledby="flow-t" style="padding-top:0"><div class="wrap grid g2" style="gap:clamp(28px,5vw,72px);align-items:start">
  <div data-reveal><span class="eyebrow"><span class="num">04</span> How the session runs</span><h2 id="flow-t">Interactive, practical and grounded in real moments.</h2><p class="lead">A typical 90-minute session. Shorter formats keep the same shape.</p>
    <div class="card glass" style="margin-top:26px"><h3 style="font-size:1.2rem">What’s included</h3><ul style="padding-left:1.1em;margin:0">{"".join(f"<li>{x}</li>" for x in included)}</ul><p class="form-note" style="margin-top:12px">Inclusions are confirmed in your proposal.</p></div>
  </div>
  <ol class="timeline" data-reveal data-reveal-delay="1">{flow}</ol>
</div></section>

<section class="section" aria-labelledby="fw-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">05</span> Wherever you teach</span><h2 id="fw-t">Connected to your framework.</h2><p class="lead">The same practical workshop, mapped to the early years framework your school works with.</p></div>
  <div class="tabs glass" data-reveal><div class="tablist" role="tablist" aria-label="Choose your country">{tablist}</div>{panels}</div>
</div></section>

<section class="section" aria-labelledby="ways-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">06</span> Ways to take this workshop</span><h2 id="ways-t">Start small, or make it part of something bigger.</h2><p class="lead">Every school’s needs are different, so we quote each proposal individually rather than publish fixed prices.</p></div>
  <div class="tiers">{tiers}</div>
</div></section>

<section class="section" aria-labelledby="fac-t" style="padding-top:0"><div class="wrap">
  <div class="facilitator glass" data-reveal>
    {ph("Founder photo", "Image to be uploaded", "", f1.get("photo", ""), f1["name"])}
    <div><span class="eyebrow">Your facilitator</span><h2 id="fac-t" style="font-size:1.9rem">{e(f1["name"])}</h2><p class="lead" style="font-size:1.08rem">{e(f1["bio"])}</p>
      <p>Sessions are led by Sunny Sprouts founders, who bring Australian early childhood teaching experience and model the same warm, responsive practice we hope educators will use with children.</p><a href="/about/" class="more">About the founders →</a></div>
  </div>
</div></section>

<section class="section" id="request" aria-labelledby="req-t" style="padding-top:0"><div class="wrap grid g2" style="gap:clamp(28px,5vw,64px);align-items:start">
  <div data-reveal><span class="eyebrow"><span class="num">07</span> Request this workshop</span><h2 id="req-t">Tell us about your team.</h2>
    <p class="lead">Share a few details and we’ll send a tailored proposal for {e(c["code"])}: format, timing and investment.</p>
    <ul class="chips" style="list-style:none;padding:0;margin:22px 0 0"><li class="chip">{ic("check")} No obligation</li><li class="chip">{ic("check")} Reply within {e(SITE["responseTime"])}</li><li class="chip">{ic("check")} Online or in person</li></ul>
    <div class="faq" style="margin-top:36px"><h3>Questions educators ask</h3>{faq}</div>
  </div>
  <div data-reveal data-reveal-delay="1">{enquiry_form("workshop", w, compact=True)}</div>
</div></section>

<section class="section pairs" aria-labelledby="pairs-t" style="padding-top:0"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow">Pairs well with</span><h2 id="pairs-t">Build a connected program.</h2></div>
  <div class="grid g3">{pairs}</div>
</div></section>

<div class="sticky-cta glass"><span>{e(c["code"])} · {e(short_title(w))}</span>{btn("Request", "#request", "", True, 'aria-label="Request this workshop"').replace('class="btn', 'class="btn btn--sm')}</div>'''
    schema = [
        {"@context": "https://schema.org", "@type": "Service", "name": f'{c["code"]} {w["title"]} — workshop for early childhood educators',
         "serviceType": "Professional development workshop for early childhood educators", "description": c["metaDesc"], "url": URL + path,
         "provider": {"@type": "EducationalOrganization", "@id": URL + "/#org", "name": "Sunny Sprouts", "url": URL + "/"},
         "areaServed": ["IN", "AU", "GB", "US"], "audience": {"@type": "EducationalAudience", "educationalRole": "teacher"},
         "availableChannel": {"@type": "ServiceChannel", "serviceUrl": URL + path + "#request"}},
        crumbs_ld([("Home", "/"), ("Professional Development", "/professional-development/"), (f'{c["code"]} {short_title(w)}', path)]),
    ]
    page(path, c["seoTitle"], c["metaDesc"], body, "/professional-development/", schema,
         extra_body_attrs=f'data-page="landing" data-lp="{c["code"]}"', priority="0.9")

# --------------------------------------------------------------------------------------------
# CATALOGUE
# --------------------------------------------------------------------------------------------
def build_catalogue():
    groups = ""
    for cat in WS["categories"]:
        items = [w for w in WORKSHOPS if w["category"] == cat["id"]]
        groups += f'<section class="cat-group" aria-labelledby="c-{cat["id"]}"><h2 id="c-{cat["id"]}">{e(cat["name"])} <small>{len(items)} workshops</small></h2><div class="grid g3">{"".join(ws_card(w, i % 3) for i, w in enumerate(items))}</div></section>'
    copts = opts([c["name"] for c in WS["categories"]], "All categories")
    copts = '<option value="">All categories</option>' + "".join(f'<option value="{c["id"]}">{e(c["name"])}</option>' for c in WS["categories"])
    popts = '<option value="">All pillars</option>' + "".join(f'<option value="{p["id"]}">{e(p["name"])}</option>' for p in PILLARS)
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("Professional Development", "/professional-development/")])}
  <span class="eyebrow">Professional development</span>
  <h1>Professional development workshops for early childhood educators</h1>
  <p class="lead">Twenty practical workshops across five areas of early childhood practice, each designed for educators and leaders working with children aged 3–6. Most run for 60–90 minutes, online, in person or hybrid.</p>
</div></section>
<section style="padding-bottom:40px"><div class="wrap" id="catalogue">
  <div class="filters glass" role="search">
    <div class="search">{ic("search")}<label class="sr-only" for="f-search">Search workshops</label><input id="f-search" type="search" placeholder="Search by topic, e.g. behaviour, play, transitions"></div>
    <label class="sr-only" for="f-category">Category</label><select id="f-category">{copts}</select>
    <label class="sr-only" for="f-pillar">Pillar</label><select id="f-pillar">{popts}</select>
    <label class="sr-only" for="f-status">Availability</label><select id="f-status"><option value="">Any availability</option><option value="featured">Featured</option><option value="soon">Coming soon</option></select>
    <span class="chip" id="cat-count" aria-live="polite">20 workshops</span>
  </div>
  {groups}
  <p class="empty" id="cat-empty">No workshops match that search. Try another word, or <a href="#" data-open-chat>ask our helper</a>.</p>
</div></section>
<section class="section--tight"><div class="wrap"><div class="card glass" style="display:flex;flex-wrap:wrap;gap:20px;align-items:center;justify-content:space-between" data-reveal>
  <div style="max-width:620px"><h2 style="font-size:1.6rem;margin:0 0 6px">Not sure where to start?</h2><p style="margin:0;color:var(--muted)">Tell us what’s happening in your classrooms and we’ll recommend the right workshops, or build a program around your priorities.</p></div>
  {btn("Get a recommendation", "/contact/")}
</div></div></section>'''
    items = [{"@type": "ListItem", "position": i + 1, "name": f'{w["code"]} {w["title"]}', **({"url": f'{URL}/professional-development/{w["slug"]}/'} if w.get("slug") else {})} for i, w in enumerate(WORKSHOPS)]
    page("/professional-development/", "Preschool Teacher Training Workshops | Early Childhood PD | Sunny Sprouts",
         "Browse 20 practical professional development workshops for preschool educators: social development, co-regulation, attachment, inclusion, play and more.",
         body, "/professional-development/",
         [crumbs_ld([("Home", "/"), ("Professional Development", "/professional-development/")]),
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Sunny Sprouts professional development workshops", "itemListElement": items}],
         extra_body_attrs='data-page="catalogue"', priority="0.9")

# --------------------------------------------------------------------------------------------
# ABOUT
# --------------------------------------------------------------------------------------------
def build_about():
    fs = SITE["founders"]
    founders = "".join(f'''<article class="founder" data-reveal data-reveal-delay="{i}">{ph("Founder photo " + str(i+1), "Image to be uploaded (portrait, 4:5)", "portrait", f.get("photo", ""), f["name"])}
      <div class="card glass" style="margin-top:-60px;margin-inline:16px;position:relative;z-index:3"><h3 style="margin-bottom:2px">{e(f["name"])}</h3><p style="margin:0 0 10px;color:var(--terra);font-weight:600;font-size:.94rem">{e(f["role"])}</p><p style="margin:0">{e(f["bio"])}</p></div></article>''' for i, f in enumerate(fs))
    values = [("heart", "", "Safe", "Every child deserves to feel physically and emotionally safe."), ("users", "sun", "Valued", "Children’s voices, cultures and families matter."),
              ("spark", "sage", "Capable", "We see children as competent, curious learners."), ("puzzle", "terra", "Included", "Practice that welcomes every child, including neurodivergent children."),
              ("eye", "", "Understood", "Behaviour is communication, and we listen.")]
    vals = "".join(f'<article class="card glass" data-reveal data-reveal-delay="{i % 3}"><div class="icon-badge {c}">{ic(icn)}</div><h3>{t}</h3><p>{d}</p></article>' for i, (icn, c, t, d) in enumerate(values))
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("About us", "/about/")])}
  <span class="eyebrow">About Sunny Sprouts</span>
  <h1>Every child deserves to feel safe, valued and understood.</h1>
  <p class="lead">Sunny Sprouts was founded on that belief. We empower early childhood educators through practical professional learning, and support schools to create responsive, inclusive and meaningful learning environments.</p>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="founders-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">01</span> The founders</span><h2 id="founders-t">Two educators, one shared belief.</h2></div>
  <div class="founders">{founders}</div>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="story-t"><div class="wrap purpose">
  <div data-reveal><span class="eyebrow"><span class="num">02</span> Our story</span><h2 id="story-t">From Australian classrooms to India’s early learning community.</h2></div>
  <div data-reveal data-reveal-delay="1">
    <p class="lead">Our founders bring Australian early childhood teaching experience, including a Graduate Diploma in Early Childhood Education from Victoria University.</p>
    <p>In Australian classrooms, they saw what becomes possible when educators deeply understand child development: calmer rooms, richer play, children who feel they belong. Sunny Sprouts exists to share that practice with educators in India and beyond, adapted with care to local contexts, languages and cultures rather than copied across.</p>
    <p><em>Founder biographies and photographs will be added here once confirmed.</em></p>
  </div>
</div>
<div class="wrap" style="margin-top:clamp(28px,4vw,48px)" data-reveal>{art("about-path", "Two wood slices joined by a winding path of river pebbles", "wide", "(max-width: 1200px) 100vw, 1200px", caption="Two places, one path: practice shared with care, never simply copied across.")}</div>
</section>
<section class="section" style="padding-top:0"><div class="wrap grid g2">
  <article class="card glass" data-reveal style="padding:clamp(28px,4vw,44px)"><span class="eyebrow">Our mission</span><p class="big-quote" style="font-size:1.5rem">To empower educators through practical professional learning, and support schools in creating responsive, inclusive and meaningful learning environments.</p></article>
  <article class="card glass" data-reveal data-reveal-delay="1" style="padding:clamp(28px,4vw,44px)"><span class="eyebrow">Our vision</span><p class="big-quote" style="font-size:1.5rem;border-color:var(--sage)">An early childhood education culture that values relationships, play, children’s voices and holistic development.</p></article>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="values-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">03</span> What we believe</span><h2 id="values-t">Five words that guide everything we do.</h2></div>
  <div class="grid g3">{vals}<article class="card glass" data-reveal data-reveal-delay="2" style="display:grid;place-items:center">{stamp("about")}</article></div>
</div></section>
{cta_band("Let’s talk about your school.", "Whether you need a single workshop or a long-term partner, we’d love to hear what’s happening in your classrooms.")}'''
    person = [{"@type": "Person", "name": f["name"], "jobTitle": f["role"], "worksFor": {"@id": URL + "/#org"}} for f in fs if f["name"] != "Founder name"]
    org = {"@context": "https://schema.org", **ORG}
    if person: org["founder"] = person
    page("/about/", "About Sunny Sprouts | Early Childhood Educators & Founders",
         "Meet the founders of Sunny Sprouts: early childhood educators with Australian teaching experience, supporting preschools in India and around the world.",
         body, "/about/", [org, crumbs_ld([("Home", "/"), ("About us", "/about/")])], 'data-page="about"', priority="0.7")

# --------------------------------------------------------------------------------------------
# PHILOSOPHY
# --------------------------------------------------------------------------------------------
def build_philosophy():
    bbb = [("Belonging", "Children experience connection, identity, acceptance and meaningful relationships with the people and places around them.", ""),
           ("Being", "Childhood has value today, not only as preparation for school. Children’s voices, interests and experiences matter now.", "sun"),
           ("Becoming", "Children develop capabilities, knowledge and identities through meaningful experiences, and that journey continues throughout life.", "sage")]
    bbb_alt = ["Five wool balls gathered close together", "A single smooth stone resting on a wood slice", "Three wooden leaves, each one larger than the last"]
    b = "".join(f'<article class="card glass pillar-tile" data-reveal data-reveal-delay="{i}"><figure class="art tile-art">{art_img("philosophy-" + t.lower(), bbb_alt[i], "(max-width: 860px) 100vw, 400px")}<span class="dapple" aria-hidden="true"></span></figure><h3>{t}</h3><p>{d}</p></article>' for i, (t, d, c) in enumerate(bbb))
    pp = [("Social", "Friendships and participation."), ("Emotional", "Security, emotional literacy and co-regulation."), ("Communication", "Meaningful expression and understanding."),
          ("Independence", "Choices, confidence and agency."), ("Play", "Curiosity, exploration and extending interests.")]
    pillars = "".join(f'<li class="glass" data-reveal><strong style="font-family:var(--serif);color:var(--forest);font-size:1.15rem">{t}</strong><br>{d}</li>' for t, d in pp)
    fw = [("EYLF V2.0", "Belonging, Being and Becoming: The Early Years Learning Framework for Australia (V2.0)."), ("VEYLDF", "The Victorian Early Years Learning and Development Framework."),
          ("NCF-FS", "India’s National Curriculum Framework for Foundational Stage."), ("EYFS", "The Early Years Foundation Stage statutory framework (England)."),
          ("DAP", "NAEYC’s position statement on Developmentally Appropriate Practice (United States).")]
    fws = "".join(f'<article class="card glass" data-reveal><h3 style="font-size:1.25rem">{t}</h3><p>{d}</p></article>' for t, d in fw)
    commitments = [("shield", "Child safety", "Safety and safeguarding come before everything else."), ("puzzle", "Inclusion", "Every child can participate meaningfully."),
                   ("spark", "Neurodiversity-affirming", "Strengths-based, accessible practice."), ("globe", "Cultural responsiveness", "Respect for languages, identities and family knowledge."),
                   ("heart", "Trauma-informed", "Predictability, felt safety and responsive relationships."), ("compass", "Intentional teaching", "Purposeful decisions, not accidental ones."),
                   ("eye", "Critical reflection", "Asking honestly what is working, and for whom.")]
    cm = "".join(f'<article class="card glass" data-reveal data-reveal-delay="{i % 3}"><div class="icon-badge">{ic(icn)}</div><h3>{t}</h3><p>{d}</p></article>' for i, (icn, t, d) in enumerate(commitments))
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("Our philosophy", "/our-philosophy/")])}
  <span class="eyebrow">Our philosophy</span>
  <h1>Children are capable, competent and curious. Our practice starts there.</h1>
  <p class="lead">We see children as active participants in their own learning. Our approach draws on contemporary early childhood frameworks and research, adapted thoughtfully to each school’s context.</p>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="bbb-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">01</span> Belonging, Being, Becoming</span><h2 id="bbb-t">Three ideas at the heart of early childhood.</h2></div>
  <div class="grid g3">{b}</div>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="pp-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">02</span> Five pillars in practice</span><h2 id="pp-t">What this looks like in a classroom.</h2></div>
  <ol class="outcomes" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">{pillars}</ol>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="fw-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">03</span> Frameworks that inform us</span><h2 id="fw-t">Grounded in research, adapted to your context.</h2><p class="lead">{FRAMEWORK_NOTE}</p></div>
  <div class="grid g3">{fws}</div>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="cm-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">04</span> Our commitments</span><h2 id="cm-t">Child-centred, with safe and respectful boundaries.</h2><p class="lead">Child-centred education doesn’t mean an absence of structure. It means boundaries that are safe, respectful and explained.</p></div>
  <div class="grid g3">{cm}</div>
</div></section>
{cta_band()}'''
    page("/our-philosophy/", "Our Philosophy: Belonging, Being and Becoming | Sunny Sprouts",
         "Our early childhood philosophy: children as capable learners, Belonging, Being and Becoming, five developmental pillars and practice informed by EYLF, NCF-FS and EYFS.",
         body, "/our-philosophy/", [crumbs_ld([("Home", "/"), ("Our philosophy", "/our-philosophy/")])], 'data-page="philosophy"', priority="0.6")

# --------------------------------------------------------------------------------------------
# CONSULTANCY
# --------------------------------------------------------------------------------------------
def build_consultancy():
    services = [("eye", "", "Needs assessment & observation", "School needs assessment and classroom observations, always with appropriate permissions."),
                ("users", "sun", "Professional development & coaching", "Targeted workshops, educator coaching and mentoring that build confidence over time."),
                ("compass", "sage", "Curriculum & environments", "Curriculum development, responsive planning and learning environment support."),
                ("shield", "terra", "Inclusion & safeguarding", "Inclusive education and child safeguarding practice support, aligned with applicable local requirements."),
                ("spark", "", "Quality improvement", "Quality improvement planning, implementation feedback and reflective evaluation.")]
    sv = "".join(f'<article class="card glass" data-reveal data-reveal-delay="{i % 3}"><div class="icon-badge {c}">{ic(icn)}</div><h3>{t}</h3><p>{d}</p></article>' for i, (icn, c, t, d) in enumerate(services))
    steps = [("Discovery", "Conversations with leaders and educators about your goals, context and challenges."), ("Observation & analysis", "Respectful classroom observation and professional analysis of what we see."),
             ("Tailored improvement plan", "Clear, realistic priorities agreed together, never a generic template."), ("Learning & implementation", "Professional development and hands-on support to put the plan into practice."),
             ("Coaching & evaluation", "Feedback, coaching and reflection to sustain the change and plan what’s next.")]
    path = "".join(f'<li class="step" data-reveal data-reveal-delay="{i % 3}"><div class="dot glass">{i+1}</div><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    pk = [("Start here", "Single workshop", "Targeted professional learning with practical takeaway resources.", ["One focused workshop", "Take-home resources", "Online, in person or hybrid"], False),
          ("Build capability", "Educator development program", "Selected workshops, implementation guidance and follow-up reflection.", ["Several connected workshops", "Implementation guidance", "Follow-up reflection"], False),
          ("Whole school", "School transformation partnership", "Needs assessment, observation, coaching, curriculum support and quality improvement.", ["Needs assessment & observation", "Coaching & curriculum support", "Quality improvement plan"], True),
          ("Your priorities", "Custom consultancy", "Specialised support designed around your school’s identified priorities.", ["Scoped with you", "Flexible timeline", "Specialist focus areas"], False)]
    pks = "".join(f'<article class="tier glass card{" featured" if f else ""}" data-reveal data-reveal-delay="{i % 3}"><span class="kicker">{k}</span><h3>{t}</h3><p>{d}</p><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul>{btn("Request a quote", "/contact/?package=" + t.replace(" ", "%20") + "#enquiry", "sun" if f else "ghost")}</article>' for i, (k, t, d, li, f) in enumerate(pk))
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("School consultancy", "/school-consultancy/")])}
  <span class="eyebrow">School consultancy</span>
  <h1>An improvement partner for early learning schools, not just a workshop provider.</h1>
  <p class="lead">Every school receives support tailored to its needs, context and resources. We work alongside owners, principals and educational leaders to make practical, lasting improvements in how children are taught and cared for.</p>
  <div class="btn-row" style="margin-top:26px">{btn("Request a consultation", "/contact/?package=Custom%20consultancy#enquiry")}<a class="btn btn--ghost" href="#packages">See packages</a></div>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="sv-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">01</span> Consultancy services</span><h2 id="sv-t">Support across the whole school.</h2></div>
  <div class="grid g3">{sv}</div>
</div></section>
<section class="section" style="padding-top:0" aria-labelledby="pr-t"><div class="wrap">
  <div class="section-head center" data-reveal><span class="eyebrow"><span class="num">02</span> Our process</span><h2 id="pr-t">Five stages, one partnership.</h2></div>
  <div data-reveal style="margin-bottom:clamp(20px,3vw,36px)">{art("consultancy-stages", "Five wood slices in a row, each holding a little more than the last: a pebble, two pebbles, a ring, a ring with a ball, and finally a wooden sun", "wide stages-art", "(max-width: 1200px) 100vw, 1200px")}</div>
  <ol class="path" style="list-style:none;padding:0;margin:0">{path}</ol>
</div></section>
<section class="section" id="packages" style="padding-top:0" aria-labelledby="pk-t"><div class="wrap">
  <div class="section-head" data-reveal><span class="eyebrow"><span class="num">03</span> Proposed packages</span><h2 id="pk-t">Choose a starting point.</h2><p class="lead">We quote each package individually, based on your team size, format and the level of support you need.</p></div>
  <div class="grid g4" style="align-items:stretch">{pks}</div>
  <p class="form-note" style="margin-top:22px">We don’t promise specific educational outcomes or regulatory certification. We commit to thoughtful, evidence-informed support and honest feedback.</p>
</div></section>
{cta_band("Ready to talk about your school?", "Share your goals and challenges. We’ll suggest a starting point, with no obligation.")}'''
    schema = [{"@context": "https://schema.org", "@type": "Service", "name": "Early childhood school consultancy", "serviceType": "Preschool educational consultancy",
               "description": "Needs assessment, classroom observation, educator coaching, curriculum support and quality improvement for early learning schools.",
               "provider": {"@type": "EducationalOrganization", "@id": URL + "/#org", "name": "Sunny Sprouts"}, "areaServed": ["IN", "AU", "GB", "US"], "url": URL + "/school-consultancy/"},
              crumbs_ld([("Home", "/"), ("School consultancy", "/school-consultancy/")])]
    page("/school-consultancy/", "Preschool Educational Consultancy & School Improvement | Sunny Sprouts",
         "Early childhood school consultancy: needs assessment, classroom observation, educator coaching, curriculum support and quality improvement for preschools.",
         body, "/school-consultancy/", schema, 'data-page="consultancy"', priority="0.8")

# --------------------------------------------------------------------------------------------
# RESOURCES + ARTICLE
# --------------------------------------------------------------------------------------------
ARTICLE_PATH = "/resources/co-regulation-in-early-childhood/"
def build_resources():
    upcoming = [("Why children need connection before correction", "Emotional wellbeing"), ("Understanding behaviour as communication", "Child development"),
                ("What does child agency really mean?", "Child development"), ("Creating inclusive group-time experiences", "Inclusion"),
                ("How loose parts transform children’s play", "Play"), ("From observation to meaningful curriculum planning", "Curriculum")]
    cats = ["Child development", "Emotional wellbeing", "Inclusion", "Play", "Child safety", "Curriculum", "Reflection", "Leadership"]
    cards = (f'<a class="card glass" href="{ARTICLE_PATH}" data-reveal style="grid-column:span 2;display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:center">'
             f'{art("article-coregulation", "A small terracotta stone nestled beside a larger grey stone on a wood slice", "landscape", "(max-width: 860px) 100vw, 560px")}'
             f'<div><div class="chips" style="margin-bottom:14px"><span class="chip">Emotional wellbeing</span><span class="chip sun">New</span></div><h2 style="font-size:1.9rem">Emotional regulation begins with co-regulation</h2>'
             f'<p>Young children can’t calm down on command, but they can borrow calm from us. What co-regulation is, why it matters and four everyday ways to offer it.</p><span class="more">Read the article {ic("arrow")}</span></div></a>')
    cards += "".join(f'<article class="card glass" data-reveal data-reveal-delay="{i % 3}"><div class="chips" style="margin-bottom:14px"><span class="chip">{c}</span><span class="chip soon">Coming soon</span></div><h3>{t}</h3></article>' for i, (t, c) in enumerate(upcoming))
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("Knowledge Hub", "/resources/")])}
  <span class="eyebrow">Knowledge Hub</span>
  <h1>Practical, evidence-informed reading for early childhood educators</h1>
  <p class="lead">Short, useful articles on child development, emotional wellbeing, inclusion, play and leadership, written for real classrooms.</p>
  <div class="chips" style="margin-top:22px">{"".join(f'<span class="chip">{c}</span>' for c in cats)}</div>
</div></section>
<section style="padding-bottom:40px"><div class="wrap"><div class="grid g3" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">{cards}</div></div></section>
{cta_band("Want ideas like these in your classrooms?", "Our workshops turn these ideas into practice your whole team can share.")}'''
    page("/resources/", "Knowledge Hub: Early Childhood Articles for Educators | Sunny Sprouts",
         "Practical, evidence-informed articles for preschool educators on child development, co-regulation, inclusion, play, curriculum and leadership.",
         body, "/resources/", [crumbs_ld([("Home", "/"), ("Knowledge Hub", "/resources/")])], 'data-page="resources"', priority="0.6")

def build_article():
    toc = [("what", "What is co-regulation?"), ("why", "Why young children can’t just calm down"), ("how", "Four everyday ways to co-regulate"), ("you", "Looking after your own calm"), ("next", "From co-regulation to self-regulation")]
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("Knowledge Hub", "/resources/"), ("Co-regulation in early childhood", ARTICLE_PATH)])}
  <span class="eyebrow">Emotional wellbeing</span>
  <h1 style="max-width:18ch">Emotional regulation begins with co-regulation</h1>
  <div class="byline"><span>By the Sunny Sprouts team</span><span>·</span><time datetime="{TODAY}">Updated {datetime.date.today().strftime("%-d %B %Y")}</time><span>·</span><span>6 min read</span></div>
</div></section>
<div class="wrap" style="margin-bottom:clamp(28px,4vw,48px)">{art("article-coregulation", "A small terracotta stone nestled beside a larger grey stone on a wood slice: borrowing calm", "wide", "(max-width: 1200px) 100vw, 1200px", eager=True)}</div>
<section style="padding-bottom:60px"><div class="wrap article-layout">
  <article class="prose">
    <p class="lead">Every educator has asked a child to “calm down” and watched it make no difference at all. That isn’t defiance. For most children aged 3–6, the ability to calm themselves is still being built, and it’s built with the help of a calm adult.</p>
    <h2 id="what">What is co-regulation?</h2>
    <p>Co-regulation is the warm, responsive support an adult offers to help a child manage strong feelings and return to a state where they can think, play and learn. The adult lends their own calm through their tone of voice, body language, presence and words, until the child can find their way back.</p>
    <p>Self-regulation, the ability to manage feelings and behaviour independently, grows out of thousands of these co-regulated moments. Children don’t learn it from being told; they learn it from being shown, again and again.</p>
    <blockquote>Young children borrow calm from the adults around them before they can find it on their own.</blockquote>
    <h2 id="why">Why young children can’t just “calm down”</h2>
    <p>In the early years, the parts of the brain that help with planning, impulse control and thinking things through are still developing. When a child is overwhelmed, whether by disappointment at pack-up time, a toy taken by a friend or a noisy room, their stress response can take over. In that moment, reasoning, consequences and long explanations rarely land.</p>
    <p>What helps is connection first. When a child feels safe again, they can start to listen, reflect and learn from what happened.</p>
    <h2 id="how">Four everyday ways to co-regulate</h2>
    <h3>1. Get close and get low</h3>
    <p>Move to the child’s eye level, keep your body relaxed and your voice soft and slow. Your presence says “you’re not alone with this” before you’ve said a word.</p>
    <h3>2. Name the feeling</h3>
    <p>Simple words like “You’re really disappointed. You wanted more time with the blocks” help children make sense of what they feel. Naming a feeling doesn’t mean agreeing with the behaviour; it means you understand.</p>
    <h3>3. Hold the boundary, warmly</h3>
    <p>Children still need safe limits. “I won’t let you throw the blocks. I’m right here to help you” keeps everyone safe while staying connected. Calm and firm can go together.</p>
    <h3>4. Reflect together later</h3>
    <p>Once everyone is calm, a short, gentle conversation helps a child connect the feeling, what happened and what they might try next time. Picture books and visual feelings charts can make this easier.</p>
    <h2 id="you">Looking after your own calm</h2>
    <p>Co-regulation depends on the adult being regulated too, and that’s hard on a busy day. Educators can only lend calm they have. Small team habits help: noticing your own signs of stress, taking a slow breath before stepping in, and having a colleague who can tag in when you need a moment.</p>
    <h2 id="next">From co-regulation to self-regulation</h2>
    <p>Over time, the words, strategies and sense of safety you offer become the child’s own. You might hear a four-year-old say to a friend, “It’s okay, take a big breath.” That’s co-regulation becoming self-regulation, and it’s one of the most valuable things an early childhood educator can give.</p>
    <div class="card glass" style="margin-top:40px"><span class="eyebrow">Go deeper with your team</span><h3 style="margin-top:0">PD02 Emotional Intelligence, Emotional Regulation and Co-regulation</h3><p>A practical 60–90 minute workshop with scripts, role-play and routines your whole team can use.</p>{btn("Explore the workshop", "/professional-development/emotional-regulation-co-regulation-workshop/")}</div>
  </article>
  <aside class="toc glass" aria-label="On this page"><strong style="font-family:var(--serif);color:var(--forest);font-size:1.1rem;display:block;margin-bottom:10px">On this page</strong><ol>{"".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)}</ol></aside>
</div></section>
{cta_band()}'''
    schema = [{"@context": "https://schema.org", "@type": "Article", "headline": "Emotional regulation begins with co-regulation",
               "description": "What co-regulation is, why young children can’t simply calm down, and four everyday ways early childhood educators can offer it.",
               "datePublished": TODAY, "dateModified": TODAY, "image": URL + "/assets/img/og-image.png", "mainEntityOfPage": URL + ARTICLE_PATH,
               "author": {"@type": "Organization", "name": "Sunny Sprouts", "url": URL + "/"}, "publisher": {"@id": URL + "/#org", "@type": "EducationalOrganization", "name": "Sunny Sprouts", "logo": URL + "/assets/img/logo-512.png"}},
              crumbs_ld([("Home", "/"), ("Knowledge Hub", "/resources/"), ("Co-regulation in early childhood", ARTICLE_PATH)])]
    page(ARTICLE_PATH, "What Is Co-regulation in Early Childhood? 4 Everyday Strategies | Sunny Sprouts",
         "Why young children can’t just calm down, and four practical co-regulation strategies educators can use every day to build emotional regulation in ages 3–6.",
         body, "/resources/", schema, 'data-page="article"', og_type="article", priority="0.6")

# --------------------------------------------------------------------------------------------
# CONTACT + THANK YOU
# --------------------------------------------------------------------------------------------
def build_contact():
    direct = []
    if SITE.get("email"): direct.append(f'<li>{ic("mail")} <a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></li>')
    if SITE.get("whatsapp"): direct.append(f'<li>{ic("chat")} <a href="https://wa.me/{"".join(c for c in SITE["whatsapp"] if c.isdigit())}" target="_blank" rel="noopener">WhatsApp us</a></li>')
    direct_html = ("<ul style='list-style:none;padding:0;margin:0;display:grid;gap:10px'>" + "".join(direct) + "</ul>") if direct else '<p class="form-note">Business email and WhatsApp details will appear here once confirmed.</p>'
    steps = [("We read your enquiry", f"A member of our team reviews it personally, usually within {SITE['responseTime']}."), ("A short conversation", "We ask a few questions about your school, team and priorities."), ("Your tailored proposal", "Format, timing, inclusions and investment, with no obligation.")]
    st = "".join(f'<li style="display:grid;grid-template-columns:40px 1fr;gap:12px;margin-bottom:16px"><span class="dot" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:var(--sun-soft);font:italic 600 1.1rem var(--serif);color:var(--forest)">{i+1}</span><div><strong style="color:var(--forest)">{t}</strong><br><span style="color:var(--muted);font-size:.96rem">{d}</span></div></li>' for i, (t, d) in enumerate(steps))
    body = f'''
<section class="page-hero"><div class="wrap">
  {crumbs_html([("Home", "/"), ("Contact", "/contact/")])}
  <span class="eyebrow">Contact</span>
  <h1>Let’s grow together.</h1>
  <p class="lead">Tell us about your school and your professional learning or improvement needs. We’ll respond with a thoughtful, tailored proposal.</p>
</div></section>
<section id="enquiry" style="padding-bottom:40px"><div class="wrap" style="display:grid;grid-template-columns:1.5fr 1fr;gap:clamp(24px,4vw,48px);align-items:start">
  <div>{enquiry_form("contact")}</div>
  <aside style="display:grid;gap:20px;position:sticky;top:110px">
    <div class="card glass"><h2 style="font-size:1.4rem">What happens next</h2><ol style="list-style:none;padding:0;margin:14px 0 0">{st}</ol></div>
    <div class="card glass"><h2 style="font-size:1.4rem">Prefer to reach us directly?</h2>{direct_html}<p style="margin:14px 0 0"><a href="#" data-open-chat class="more">Ask our helper a quick question →</a></p></div>
    <div class="card glass" style="display:flex;gap:16px;align-items:center">{stamp("contact")}<p class="form-note" style="margin:0">Please don’t share children’s names, photos or personal details through this form.</p></div>
  </aside>
</div></section>
<style>@media (max-width: 900px) {{ #enquiry .wrap {{ grid-template-columns: 1fr !important; }} #enquiry aside {{ position: static !important; }} }} #enquiry .stamp {{ width: 96px; height: 96px; flex: none; }}</style>'''
    page("/contact/", "Contact Sunny Sprouts | Request a Workshop or School Consultation",
         "Request a workshop, school consultation or tailored proposal from Sunny Sprouts. Tell us about your preschool and team, and we’ll reply within 2 working days.",
         body, "/contact/", [crumbs_ld([("Home", "/"), ("Contact", "/contact/")]), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact Sunny Sprouts", "url": URL + "/contact/"}],
         'data-page="contact"', priority="0.8")

def build_thanks():
    body = f'''
<section class="section"><div class="wrap" style="max-width:760px;text-align:center">
  <div style="display:grid;place-items:center;margin-bottom:24px">{stamp("ty")}</div>
  <span class="eyebrow" style="justify-content:center">Thank you</span>
  <h1>Your enquiry is on its way.</h1>
  <p class="lead" style="margin-inline:auto">Thank you for reaching out about <span id="ty-type">your school</span>. We’ll reply within {e(SITE["responseTime"])} with a few questions and next steps.</p>
  <div class="btn-row" style="justify-content:center;margin-top:28px">{btn("Read the Knowledge Hub", "/resources/", "ghost")}{btn("Back to home", "/", "")}</div>
</div></section>
<style>.section .stamp {{ width: 170px; height: 170px; }}</style>'''
    page("/thank-you/", "Thank You | Sunny Sprouts", "Thank you for your enquiry. We’ll be in touch soon.", body, noindex=True, extra_body_attrs='data-page="thank-you"')

# --------------------------------------------------------------------------------------------
# LEGAL (drafts for review)
# --------------------------------------------------------------------------------------------
DRAFT = '<p class="draft-note"><strong>Draft for legal review.</strong> This page is a starting template, not legal advice. Please have it reviewed by a qualified professional for each country you operate in before launch.</p>'
def legal(path, title, h1, desc, sections):
    body = f'''<section class="page-hero"><div class="wrap">{crumbs_html([("Home", "/"), (h1, path)])}<span class="eyebrow">Legal</span><h1>{h1}</h1><p class="form-note">Last updated: {datetime.date.today().strftime("%-d %B %Y")}</p></div></section>
<section style="padding-bottom:40px"><div class="wrap"><div class="card glass legal" style="padding:clamp(24px,4vw,48px)">{DRAFT}{sections}</div></div></section>'''
    page(path, title, desc, body, "", [crumbs_ld([("Home", "/"), (h1, path)])], 'data-page="legal"', priority="0.3")

def build_legal():
    contact = f'<a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>' if SITE.get("email") else "the contact details on our <a href=\"/contact/\">Contact page</a>"
    legal("/privacy-policy/", "Privacy Policy | Sunny Sprouts", "Privacy Policy", "How Sunny Sprouts collects, uses and protects personal information shared through this website.", f'''
<h2>Who we are</h2><p>Sunny Sprouts (“we”, “us”) provides early childhood professional development and school consultancy. This policy explains how we handle personal information collected through this website. You can contact us about privacy at {contact}.</p>
<h2>What we collect</h2><ul><li><strong>Enquiry details</strong> you choose to give us: name, role, school or organisation, country and city, email, phone or WhatsApp number, team size, age groups, interests, challenges and messages.</li><li><strong>Attribution data</strong> such as the page you came from and campaign tags (for example, UTM parameters) to understand which channels bring enquiries.</li><li><strong>Technical data</strong> such as browser type and device, collected by our hosting provider for security and reliability.</li></ul>
<p><strong>We do not ask for, and ask you not to share, identifiable information about children</strong> through this website.</p>
<h2>How we use it</h2><ul><li>To reply to your enquiry and prepare a proposal.</li><li>To deliver and administer services you request.</li><li>To understand and improve our website and advertising, only where you have consented.</li></ul><p>We do not sell personal information.</p>
<h2 id="cookies">Cookies and advertising</h2><p>Essential site features work without cookies. If you select “Accept” on our cookie banner, we may load the Meta Pixel to measure how our Facebook and Instagram advertising performs (for example, counting enquiries that follow an ad). You can change your choice at any time using “Cookie settings” in the footer. Meta processes this data under its own privacy policy.</p>
<h2>Chat helper</h2><p>The chat helper on this site runs in your browser and answers from a fixed set of basic information. Messages you type are not sent to us or stored.</p>
<h2>Sharing</h2><p>We share personal information only with service providers who help us run this website and respond to enquiries (for example, hosting, form-handling and email providers), under appropriate safeguards, or where required by law.</p>
<h2>Retention</h2><p>We keep enquiry information only as long as needed to respond and to maintain a record of our dealings with you, then delete or anonymise it.</p>
<h2>Your rights</h2><p>Depending on where you live, including under India’s Digital Personal Data Protection Act 2023, Australia’s Privacy Act 1988, the UK GDPR, and applicable US state laws, you may have rights to access, correct or delete your information, withdraw consent, or complain to a regulator. Contact us to make a request.</p>
<h2>International transfers</h2><p>Because we work across countries, your information may be processed outside your home country. We take reasonable steps to protect it wherever it is processed.</p>
<h2>Changes</h2><p>We may update this policy. The date at the top shows the latest version.</p>''')
    legal("/terms/", "Terms and Conditions | Sunny Sprouts", "Terms and Conditions", "The terms that apply to using the Sunny Sprouts website.", f'''
<h2>About these terms</h2><p>These terms apply to your use of this website. Separate written agreements or proposals will set out the terms of any workshops or consultancy services we provide.</p>
<h2>Use of the website</h2><p>You may use this website for lawful purposes. You must not misuse it, attempt to gain unauthorised access, or interfere with its operation.</p>
<h2>Information on this website</h2><p>Content is provided for general information about our services and early childhood practice. We aim to keep it accurate and current but do not guarantee it is complete or error-free. See our <a href="/educational-disclaimer/">Educational Disclaimer</a>.</p>
<h2>Services and proposals</h2><p>Descriptions of workshops and packages are indicative. Availability, inclusions, delivery format, fees and cancellation terms are confirmed in a written proposal or agreement for each engagement.</p>
<h2>Intellectual property</h2><p>The Sunny Sprouts name, logos, website content and training materials belong to Sunny Sprouts or its licensors. Workshop materials are provided for participants’ own professional use and may not be reproduced, shared or sold without written permission.</p>
<h2>Third-party links</h2><p>Links to other websites are provided for convenience. We are not responsible for their content or practices.</p>
<h2>Liability</h2><p>To the extent permitted by law, we are not liable for loss arising from reliance on general website content. Nothing in these terms limits rights you have under consumer law that cannot be excluded.</p>
<h2>Governing law</h2><p>[To be confirmed: the governing law and jurisdiction for these terms.]</p>
<h2>Contact</h2><p>Questions about these terms can be sent to {contact}.</p>''')
    legal("/educational-disclaimer/", "Educational Disclaimer | Sunny Sprouts", "Educational Disclaimer", "Important information about the educational content and frameworks referenced by Sunny Sprouts.", '''
<h2>Professional development, not a qualification</h2><p>Sunny Sprouts provides professional development and consultancy. Our workshops are not accredited qualifications, and participation does not confer a formal credential unless expressly stated in writing.</p>
<h2>Frameworks</h2><p>Our work is informed by frameworks including Belonging, Being and Becoming: The Early Years Learning Framework for Australia (V2.0), the Victorian Early Years Learning and Development Framework, India’s National Curriculum Framework for Foundational Stage, England’s Early Years Foundation Stage, and NAEYC’s Developmentally Appropriate Practice. We are not endorsed by, accredited by or affiliated with the governments or organisations that publish these frameworks. References are for context and should be read alongside the official documents.</p>
<h2>General information</h2><p>Articles and resources share general, evidence-informed guidance for educators. They are not medical, psychological, therapeutic or legal advice, and do not replace assessment by qualified professionals for individual children.</p>
<h2>Outcomes and compliance</h2><p>We do not guarantee specific educational outcomes or regulatory compliance. Schools remain responsible for meeting the requirements that apply in their jurisdiction.</p>
<h2>Images</h2><p>Images on this website are illustrative and may be generated or licensed stock imagery. They do not depict our clients unless stated.</p>''')

def build_404():
    body = f'''<section class="section"><div class="wrap" style="max-width:720px;text-align:center"><span class="eyebrow" style="justify-content:center">Page not found</span><h1>This little sprout wandered off.</h1>
<p class="lead" style="margin-inline:auto">The page you’re looking for doesn’t exist or has moved. Try one of these instead:</p>
<div class="btn-row" style="justify-content:center;margin-top:24px">{btn("Home", "/")}{btn("Workshops", "/professional-development/", "ghost")}{btn("Contact", "/contact/", "ghost")}</div></div></section>'''
    page("/404.html", "Page not found | Sunny Sprouts", "This page could not be found.", body, noindex=True, extra_body_attrs='data-page="404"')

# --------------------------------------------------------------------------------------------
def build_meta_files():
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, pr in PAGES:
        sm.append(f"  <url><loc>{URL}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(DIST, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /thank-you/\n\nSitemap: {URL}/sitemap.xml\n")
    open(os.path.join(DIST, "site.webmanifest"), "w").write(json.dumps({"name": "Sunny Sprouts", "short_name": "Sunny Sprouts", "icons": [{"src": "/assets/img/logo-512.png", "sizes": "512x512", "type": "image/png"}], "theme_color": "#23483D", "background_color": "#F8F5EC", "display": "standalone"}, indent=1))
    # Netlify-style headers / redirects (ignored by hosts that don't use them)
    open(os.path.join(DIST, "_headers"), "w").write("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n")
    open(os.path.join(DIST, "_redirects"), "w").write("/philosophy/  /our-philosophy/  301\n/workshops/  /professional-development/  301\n")

def main():
    if os.path.isdir(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(DIST, "assets"))
    build_home(); build_catalogue()
    for slug in LP:
        if slug.startswith("_"): continue
        build_landing(slug)
    build_about(); build_philosophy(); build_consultancy(); build_resources(); build_article()
    build_contact(); build_thanks(); build_legal(); build_404(); build_meta_files()
    print(f"Built {len(PAGES)} indexable pages into {DIST}")

if __name__ == "__main__":
    main()
