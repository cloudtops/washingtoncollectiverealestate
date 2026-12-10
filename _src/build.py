#!/usr/bin/env python3
"""Builds the Washington SIRcle site from _src/data.json.

Run from the repo root:  python3 _src/build.py
Writes index.html, team.html, areas.html, areas/<group>.html, properties.html and agents/<id>.html.
"""
import json, math, re, html, datetime
try:
    import markdown as _md
except ImportError:
    raise SystemExit("Missing the markdown package. Run: pip3 install markdown")
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "_src/data.json").read_text())
SHOW_PH = D.get("show_placeholders", False)
SITE = D["site"]
C = SITE["contact"]
e = html.escape

agents = [a for a in D["agents"] if SHOW_PH or not a.get("placeholder")]
AG = {a["id"]: a for a in agents}
regions = D["regions"]
for r in regions:
    r["agents"] = [i for i in r["agents"] if i in AG]
sales = [s for s in D["sales"] if SHOW_PH or not s.get("placeholder")]
GROUP_DATA = D["groups"]
GROUPS = [g["name"] for g in GROUP_DATA]
GID = {g["name"]: g["id"] for g in GROUP_DATA}

def group_url(gname, root):
    return f"{root}areas/{GID[gname]}.html"

def region_url(r, root):
    return f"{group_url(r['group'], root)}#{r['id']}"

# ---- journal posts (_src/posts/*.md) ----
J = D.get("journal", {"name": "Journal", "slug": "journal", "intro": ""})
def load_posts():
    out = []
    for f in sorted((ROOT / "_src/posts").glob("*.md")):
        raw = f.read_text()
        m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
        meta, body = ({}, raw) if not m else (dict(
            (k.strip(), v.strip()) for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)), m.group(2))
        meta = {k: v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v for k, v in meta.items()}
        meta["draft"] = meta.get("draft", "false").lower() == "true"
        if meta["draft"] and not SHOW_PH:
            continue
        meta["slug"] = f.stem
        meta["html"] = _md.markdown(body, extensions=["extra"])
        meta["dt"] = datetime.date.fromisoformat(meta.get("date", "2000-01-01"))
        out.append(meta)
    return sorted(out, key=lambda p: (p["dt"], p["slug"]), reverse=True)
posts = load_posts()

def nice_date(d):
    return d.strftime("%B %-d, %Y")

# ---- map geometry (shared with assets/js/wa-map.js) ----
wa = (ROOT / "_src/wa-map.js").read_text()
def num(k):
    return float(re.search(rf"\b{k}: (-?[\d.e-]+)", wa).group(1))
P = {k: num(k) for k in ["lat0", "lon0", "k", "minx", "miny", "s"]}
MW, MH = int(num("width")), int(num("height"))
STATE = re.search(r'state: "([^"]+)"', wa).group(1)
COUNTIES = re.search(r'counties: "([^"]+)"', wa).group(1)

def proj(lat, lon):
    x = (lon - P["lon0"]) * P["k"]
    y = -lat
    return round((x - P["minx"]) * P["s"], 1), round((y - P["miny"]) * P["s"], 1)

def coord(lat, lon):
    return f"{abs(lat):.2f}° N, {abs(lon):.2f}° W"

def tel(p):
    return "tel:+1" + re.sub(r"\D", "", p)

# ---- shared chrome ----
NAV = [("areas.html", "Areas"), ("team.html", "Agents"), (SITE["search_url"], "Search homes")] + ([("properties.html", "Sales")] if sales else []) + ([(J["slug"] + ".html", J["name"])] if posts else []) + [("index.html#contact", "Contact")]

def href(h, root):
    return h if h.startswith("http") else root + h

def ext(h):
    return ' target="_blank" rel="noopener"' if h.startswith("http") else ""

def head(title, root, desc, page):
    cur = lambda h: " aria-current=page" if "#" not in h and h != "index.html" and h.split(".")[0] == page.split(".")[0].split("/")[0] else ""
    sub = "".join(f'<a href="{group_url(g, root)}">{e(g)}</a>' for g in GROUPS)
    parts, mparts = [], []
    for h, t in NAV:
        if h == "areas.html":
            parts.append(f'<div class="nav-drop"><a href="{root}{h}"{cur(h)} aria-haspopup="true">{t}</a><div class="nav-menu">{sub}<a class="nav-menu-all" href="{root}{h}">All areas</a></div></div>')
            mparts.append(f'<a href="{root}{h}">{t}</a><div class="mobile-sub">{sub}</div>')
        else:
            parts.append(f'<a href="{href(h, root)}"{ext(h)}{cur(h)}>{t}</a>')
            mparts.append(f'<a href="{href(h, root)}"{ext(h)}>{t}</a>')
    nav, mnav = "".join(parts), "".join(mparts)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex, nofollow">' if SITE.get('noindex') else ''}
<link rel="preload" href="{root}assets/fonts/newsreader-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}styles.css">
<link rel="icon" type="image/png" sizes="32x32" href="{root}assets/img/brand/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="{root}assets/img/brand/icon-512.png">
<link rel="apple-touch-icon" href="{root}assets/img/brand/apple-touch-icon.png">
<meta name="theme-color" content="#0A2246">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Washington SIRcle">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://{SITE['domain']}/assets/img/brand/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
</head>
<body class="page-{page.split('.')[0] or 'home'}">
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <a class="wordmark" href="{root}index.html"><img class="wordmark-mark" src="{root}assets/img/brand/ws-mark-white.png" alt="" width="62" height="40"><span class="wordmark-text">Washington <span>SIR</span>cle</span></a>
  <nav class="nav" aria-label="Main">{nav}</nav>
  <a class="masthead-call" href="{tel(C['phone'])}">{e(C['phone'])}</a>
  <button class="nav-toggle" aria-expanded="false" aria-controls="mobile-nav">Menu</button>
</header>
<nav id="mobile-nav" class="mobile-nav" hidden>{mnav}<a href="{tel(C['phone'])}">Call {e(C['name'].split()[0])}, {e(C['phone'])}</a></nav>
<main id="main">
"""

def foot(root):
    email = f'<a href="mailto:{e(C["email"])}">{e(C["email"])}</a><br>' if C.get("email") else ""
    nav = "".join(f'<a href="{href(h, root)}"{ext(h)}>{t}</a>' for h, t in NAV)
    B = SITE.get("brokerage", {})
    logo = ""
    if B.get("logo") and (ROOT / B["logo"]).exists():
        logo = f'<img class="footer-brokerage" src="{root}{e(B["logo"])}" alt="{e(B["name"])}">'
    val = AG.get("val-burmester", {})
    lic = [e(C["name"]) + (f' | WA License {e(val["license"])}' if val.get("license") else "")]
    if B.get("name"):
        lic.append(e(B["name"]) + (f' | WA License {e(B["license"])}' if B.get("license") else ""))
    lic.append("Equal Housing Opportunity")
    blurb = f'<p class="footer-blurb">{e(SITE["footer_blurb"])}</p>' if SITE.get("footer_blurb") else ""
    return f"""</main>
<footer class="footer">
  <div class="footer-grid">
    <div class="footer-about">
      <img class="footer-logo" src="{root}assets/img/brand/ws-mark-white.png" alt="Washington SIRcle" width="124" height="80">
      {blurb}
      {logo}
    </div>
    <div class="footer-side">
      <p class="footer-label">Contact</p>
      <p class="footer-contact">{e(C['name'])}<br><a href="{tel(C['phone'])}">{e(C['phone'])}</a><br>{email}{e(C['office'])}</p>
      <nav class="footer-nav" aria-label="Footer">{nav}</nav>
    </div>
  </div>
  <div class="legal">
    <p>© <span data-year>2026</span> Washington SIRcle. Sotheby's International Realty® is a registered trademark licensed to Sotheby's International Realty Affiliates LLC. Each office is independently owned and operated.</p>
    <p>This is not the official website of Sotheby's International Realty, Inc., which makes no representation or warranty about the information on it, including its accuracy or completeness. Information deemed reliable but not guaranteed.</p>
    <p class="legal-lic">{' · '.join(lic)}</p>
  </div>
</footer>
<script src="{root}main.js" defer></script>
</body>
</html>
"""

def ph_class(x):
    return " is-placeholder" if x.get("placeholder") else ""

def initials(name):
    return "".join(w[0] for w in name.split()[:2]).upper()

def portrait(a, root, cls="portrait"):
    inner = f'<span class="portrait-initials" aria-hidden="true">{e(initials(a["name"]))}</span>'
    if a.get("photo"):
        inner += f'<img src="{root}{e(a["photo"])}" alt="{e(a["name"])}" loading="lazy" onerror="this.remove()">'
    return f'<div class="{cls}">{inner}</div>'

def agent_regions(aid):
    return [r for r in regions if aid in r["agents"]]

def agent_card(a, root):
    rs = ", ".join(r["name"] for r in agent_regions(a["id"])) or "Region to come"
    return f"""<a class="agent-card{ph_class(a)}" href="{root}agents/{a['id']}.html">
  {portrait(a, root)}
  <h3>{e(a['name'])}</h3>
  <p class="agent-meta">{e(rs)}</p>
  <p class="agent-brokerage">{e(a['brokerage'])}</p>
</a>"""

def sale_card(s, root):
    a = AG.get(s.get("agent"))
    img = f'<img src="{root}{e(s["photo"])}" alt="" loading="lazy" onerror="this.remove()">' if s.get("photo") else ""
    by = f'<p class="sale-agent">{e(a["name"])}</p>' if a else ""
    return f"""<article class="sale{ph_class(s)}">
  <div class="sale-photo">{img}</div>
  <p class="sale-price">{e(s['price'])}</p>
  <h3>{e(s['city'])}</h3>
  <p class="sale-note">{e(s.get('note') or '')}</p>
  {by}
</article>"""

def map_svg(only=None):
    pins = []
    for i, r in enumerate(regions):
        if only and r["group"] != only: continue
        x, y = proj(r["lat"], r["lon"])
        has = "has-agent" if r["agents"] else "open"
        pins.append(
            f'<g class="pin {has}" data-region="{r["id"]}" transform="translate({x} {y})" tabindex="0" role="button" aria-label="{e(r["name"])}">'
            f'<circle class="pin-halo" r="16"/><circle class="pin-dot" r="6.5"/></g>'
        )
    return f"""<svg class="wa-map" viewBox="-20 -20 {MW+40} {MH+40}" role="img" aria-label="Map of Washington State with the regions the SIRcle covers">
  <path class="wa-state" d="{STATE}"/>
  <path class="wa-counties" d="{COUNTIES}"/>
  {''.join(pins)}
</svg>"""

def region_payload():
    out = {}
    for r in regions:
        out[r["id"]] = {
            "name": r["name"], "group": r["group"], "line": r["line"], "coord": coord(r["lat"], r["lon"]),
            "agents": [{"id": a, "name": AG[a]["name"], "ph": bool(AG[a].get("placeholder"))} for a in r["agents"]],
            "url": region_url(r, ""), "groupUrl": group_url(r["group"], ""),
        }
    return json.dumps(out)

# ---- pages ----
def page_home():
    n_agents = len([a for a in agents if not a.get("placeholder")])
    first = C["name"].split()[0]
    region_lists = ""
    for g in GROUPS:
        items = "".join(f'<li><a href="{region_url(r, "")}">{e(r["name"])}</a></li>' for r in regions if r["group"] == g)
        region_lists += f'<div class="region-col"><h3><a href="{group_url(g, "")}">{e(g)}</a></h3><ul>{items}</ul></div>'
    sales_html = "".join(sale_card(s, "") for s in sales[:3])
    hero_style = f' style="--hero:url({e(SITE["hero_image"])})"' if SITE.get("hero_image") else ""
    hero_cap = f'<p class="hero-caption">{e(SITE["hero_caption"])}</p>' if SITE.get("hero_caption") else ""
    return head("Washington SIRcle | Sotheby's International Realty agents across Washington", "",
                "One call connects you with a Sotheby's International Realty agent who works the part of Washington you're buying or selling in.", "index.html") + f"""
<section class="hero"{hero_style}>
  <div class="hero-copy">
    <h1>Buying or selling in Washington?<br><em>Start with one call.</em></h1>
    <p class="lede">We're Sotheby's International Realty agents spread across the state. Tell {e(first)} where you're looking and she'll connect you with the member who works there.</p>
    <p class="hero-actions"><a class="hero-call" href="{tel(C['phone'])}">{e(first)} &nbsp;{e(C['phone'])}</a><a class="hero-find" href="#map">Find an agent by area</a><a class="hero-find" href="{e(SITE['search_url'])}" target="_blank" rel="noopener">Search homes for sale</a></p>
  </div>
  {hero_cap}
</section>

<section class="intro wrap">
  <div class="intro-copy">
    <h2>A referral network, not a brokerage.</h2>
    <p>Each member is a full-time agent with their own Sotheby's International Realty office. Moving from Seattle to Spokane, or selling a place on Lake Chelan while you buy on Bainbridge? You deal with one person who already knows the agents on both ends, and your listing gets in front of every member of the SIRcle.</p>
    <a class="text-link" href="team.html">Meet the agents</a>
  </div>
  <dl class="figures">
    {'<div><dt>Agents</dt><dd>'+str(n_agents)+'</dd></div>' if n_agents >= 3 else ''}
    <div><dt>Regions covered</dt><dd>{len(regions)}</dd></div>
    <div><dt>Number to call</dt><dd>1</dd></div>
  </dl>
</section>

<section class="finder" id="map">
  <div class="wrap finder-grid">
    <div class="finder-head">
      <h2>Find your local agent</h2>
      <p>Pick a spot on the map. Gold pins have a member on the ground; the rest are areas we cover through the network.</p>
      <div class="finder-card" aria-live="polite">
        <p class="finder-empty">Nothing selected yet.</p>
      </div>
    </div>
    <div class="finder-map">{map_svg()}</div>
  </div>
  <script type="application/json" id="region-data">{region_payload()}</script>
</section>

<section class="regions wrap">
  <h2>Where we work</h2>
  <div class="region-cols">{region_lists}</div>
</section>

{'<section class="sales-band">' if sales else '<template>'}
  <div class="wrap">
    <div class="section-head"><h2>Recent sales</h2><a class="text-link" href="properties.html">All sales</a></div>
    <div class="sales-grid">{sales_html}</div>
  </div>
{'</section>' if sales else '</template>'}

<section class="contact wrap" id="contact">
  {portrait(AG.get('val-burmester', {'name': C['name']}), '', 'portrait portrait-lg')}
  <div>
    <h2>Start with {e(first)}.</h2>
    <p>{e(C['name'])} runs the SIRcle and takes every first call. She'll ask what you're after and where, then introduce you to the right member.</p>
    <p class="contact-lines"><a href="{tel(C['phone'])}">{e(C['phone'])}</a>{'<br><a href="mailto:'+e(C['email'])+'">'+e(C['email'])+'</a>' if C.get('email') else ''}</p>
  </div>
</section>
""" + foot("")

def page_team():
    cards = "".join(agent_card(a, "") for a in agents)
    return head("Agents | Washington SIRcle", "", "The Sotheby's International Realty agents in the Washington SIRcle.", "team.html") + f"""
<section class="page-head wrap">
  <h1>The agents</h1>
  <p class="lede">Full-time Sotheby's International Realty agents, each working their own corner of Washington.</p>
</section>
<section class="wrap agent-grid">{cards}</section>
""" + foot("")

def page_agent(a):
    rs = agent_regions(a["id"])
    rlinks = "".join(f'<li><a href="{region_url(r, "../")}">{e(r["name"])}</a></li>' for r in rs) or "<li>Region to come</li>"
    bio = "".join(f"<p>{e(p)}</p>" for p in a.get("bio", []))
    lines = []
    if a.get("phone"): lines.append(f'<a href="{tel(a["phone"])}">{e(a["phone"])}</a>')
    if a.get("email"): lines.append(f'<a href="mailto:{e(a["email"])}">{e(a["email"])}</a>')
    if a.get("office"): lines.append(e(a["office"]))
    if a.get("license"): lines.append(f'License {e(a["license"])}')
    return head(f"{a['name']} | Washington SIRcle", "../", f"{a['name']}, {a['brokerage']}.", "agent") + f"""
<article class="bio wrap{ph_class(a)}">
  {portrait(a, '../', 'portrait portrait-xl')}
  <div class="bio-body">
    <p class="kicker"><a href="../team.html">The agents</a></p>
    <h1>{e(a['name'])}</h1>
    <p class="bio-title">{e(a['title'])}<br>{e(a['brokerage'])}</p>
    <div class="bio-text">{bio}</div>
    <div class="bio-side">
      <h2>Areas</h2><ul>{rlinks}</ul>
      <h2>Contact</h2><p>{'<br>'.join(lines) or 'Through the SIRcle: <a href="'+tel(C['phone'])+'">'+e(C['phone'])+'</a>'}</p>
    </div>
  </div>
</article>
""" + foot("../")

def area_item(r, root):
    names = ", ".join(
        f'<a class="{ "is-placeholder-text" if AG[i].get("placeholder") else ""}" href="{root}agents/{i}.html">{e(AG[i]["name"])}</a>' for i in r["agents"]
    ) or f'Through the network. <a href="{tel(C["phone"])}">Call {e(C["name"].split()[0])}</a>'
    return f"""<li class="area" id="{r['id']}">
  <h3>{e(r['name'])}</h3>
  <p class="area-coord">{coord(r['lat'], r['lon'])}</p>
  <p>{e(r['line'])}</p>
  <p class="area-agents">{names}</p>
</li>"""

def page_areas():
    cards = ""
    for g in GROUP_DATA:
        towns = ", ".join(r["name"] for r in regions if r["group"] == g["name"])
        cards += f"""<a class="group-card" href="{group_url(g['name'], '')}">
  <div class="group-card-photo"><img src="{e(g['image'])}" alt="{e(g['caption'])}" loading="lazy" style="object-position:{e(g.get('focus','center'))}"></div>
  <h2>{e(g['name'])}</h2>
  <p>{e(towns)}</p>
</a>"""
    return head("Areas we serve | Washington SIRcle", "", "Regions of Washington State covered by the Washington SIRcle.", "areas.html") + f"""
<section class="page-head wrap">
  <h1>Areas we serve</h1>
  <p class="lede">From the San Juans to Walla Walla. If you don't see your town, call anyway; someone in the network will know it.</p>
</section>
<section class="wrap group-grid">{cards}</section>
""" + foot("")

def page_group(g):
    root = "../"
    rows = "".join(area_item(r, root) for r in regions if r["group"] == g["name"])
    others = "".join(f'<a href="{group_url(o["name"], root)}">{e(o["name"])}</a>' for o in GROUP_DATA if o["id"] != g["id"])
    credit = f'<span class="credit">Photo: {e(g["credit"])} / Unsplash</span>' if g.get("credit") else ""
    return head(f"{g['name']} | Washington SIRcle", root, f"{g['intro']} Sotheby's International Realty agents in the Washington SIRcle.", "areas") + f"""
<section class="area-hero{' area-hero--right' if g.get('align') == 'right' else ''}" style="--hero:url({e(g['image'])}); --focus:{e(g.get('focus','center'))}">
  <div class="area-hero-copy wrap">
    <p class="kicker"><a href="{root}areas.html">Areas we serve</a></p>
    <h1>{'<br>'.join(g['title_lines']) if g.get('title_lines') else e(g['name'])}</h1>
    <p class="lede">{e(g['intro'])}</p>
  </div>
  <p class="hero-caption">{e(g['caption'])}{credit}</p>
</section>
<section class="wrap group-body">
  <ul class="area-list">{rows}</ul>
  <aside class="group-map">{map_svg(g['name'])}</aside>
</section>
<section class="wrap group-next">
  <p>Somewhere else in Washington?</p>
  <nav aria-label="Other areas">{others}</nav>
</section>
""" + foot(root)

def post_card(p, root):
    img = f'<div class="post-card-photo"><img src="{root}{e(p["image"])}" alt="" loading="lazy"></div>' if p.get("image") else ""
    return f"""<a class="post-card{' is-placeholder' if p['draft'] else ''}" href="{root}{J['slug']}/{p['slug']}.html">
  {img}
  <p class="post-date">{nice_date(p['dt'])}</p>
  <h2>{e(p.get('title',''))}</h2>
  <p>{e(p.get('excerpt',''))}</p>
</a>"""

def page_journal():
    cards = "".join(post_card(p, "") for p in posts)
    return head(f"{J['name']} | Washington SIRcle", "", J.get("intro", ""), J["slug"] + ".html") + f"""
<section class="page-head wrap">
  <h1>{e(J['name'])}</h1>
  <p class="lede">{e(J.get('intro',''))}</p>
</section>
<section class="wrap post-grid">{cards}</section>
""" + foot("")

def page_post(p):
    root = "../"
    img = f'<figure class="post-hero"><img src="{root}{e(p["image"])}" alt=""></figure>' if p.get("image") else ""
    by = f' · {e(p["author"])}' if p.get("author") else ""
    return head(f"{p.get('title','')} | {J['name']}", root, p.get("excerpt", ""), J["slug"]) + f"""
<article class="post wrap{' is-placeholder' if p['draft'] else ''}">
  <p class="kicker"><a href="{root}{J['slug']}.html">{e(J['name'])}</a></p>
  <h1>{e(p.get('title',''))}</h1>
  <p class="post-meta">{nice_date(p['dt'])}{by}</p>
  {img}
  <div class="post-body">{p['html']}</div>
  <p class="post-cta">Questions about your part of Washington? <a href="{tel(C['phone'])}">Call {e(C['name'].split()[0])}, {e(C['phone'])}</a></p>
</article>
""" + foot(root)

def page_sales():
    cards = "".join(sale_card(s, "") for s in sales) or "<p>Sales coming soon.</p>"
    return head("Sales | Washington SIRcle", "", "Notable sales by members of the Washington SIRcle.", "properties.html") + f"""
<section class="page-head wrap">
  <h1>Sales</h1>
  <p class="lede">A selection of homes our members have represented.</p>
</section>
<section class="wrap sales-grid sales-grid--all">{cards}</section>
""" + foot("")

def write(rel, s):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s)

write("index.html", page_home())
write("robots.txt", "User-agent: *\nDisallow: /\n" if SITE.get("noindex") else f"User-agent: *\nAllow: /\n")
write("team.html", page_team())
write("areas.html", page_areas())
for g in GROUP_DATA:
    write(f"areas/{g['id']}.html", page_group(g))
if sales:
    write("properties.html", page_sales())
elif (ROOT / "properties.html").exists():
    (ROOT / "properties.html").unlink()
jdir = ROOT / J["slug"]
if jdir.exists():
    for f in jdir.glob("*.html"): f.unlink()
if posts:
    write(J["slug"] + ".html", page_journal())
    for p in posts:
        write(f"{J['slug']}/{p['slug']}.html", page_post(p))
elif (ROOT / (J["slug"] + ".html")).exists():
    (ROOT / (J["slug"] + ".html")).unlink()
agents_dir = ROOT / "agents"
if agents_dir.exists():
    for f in agents_dir.glob("*.html"): f.unlink()
for a in agents:
    write(f"agents/{a['id']}.html", page_agent(a))
print(f"built {4 + len(GROUP_DATA) + len(agents)} pages ({len(agents)} agents, {len(regions)} regions, {len(sales)} sales, {len(posts)} posts, placeholders {'on' if SHOW_PH else 'off'})")
