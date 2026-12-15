#!/usr/bin/env python3
"""Generates every page of incognitogeneration.com (v3, one design system for the whole domain).
Run from anywhere:  python3 _src/build.py
Shared layout and all page bodies live here; game data lives in games.py, the Elemental Arena page in arena.py,
and the Final Stand legal texts (verbatim, never edited here) in legal/*.html. _src/ is not served by GitHub Pages."""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
sys.path.insert(0, str(SRC))
import games as G  # noqa: E402
G.H = sys.modules[__name__]  # games.py media blocks call back into the helpers below

esc = html.escape
DOMAIN = "https://incognitogeneration.com"
EMBLEM = "/assets/studio/img/emblem.png"   # the masks-with-monocle master, keyed; PNG for og.py and JSON-LD
EMBLEM_WEB = "/assets/studio/img/emblem.webp"   # 236 px, footer + record labels
EMBLEM_SM = "/assets/studio/img/emblem-64.webp"   # nav
# One policy for every page. Inline style attributes stay allowed (layout uses them); scripts are files only.
# JSON-LD blocks are data, not script, so they need no script-src entry.
CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: https://*.mzstatic.com https://i.ytimg.com",
    "font-src 'self'",
    "media-src 'self' https://audio-ssl.itunes.apple.com",
    "connect-src 'self' https://formsubmit.co",
    "frame-src https://www.youtube-nocookie.com",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self' https://formsubmit.co",
])

# ------------------------------------------------------------------ people + links
XIDIK = {"linkedin": "https://www.linkedin.com/in/xidik", "instagram": "", "facebook": "", "x": "", "higgsfield": "https://higgsfield.ai/@xidik"}
SLAVA = {"linkedin": "https://www.linkedin.com/in/viacheslav-zhovtenko-b3830b163/", "instagram": "", "facebook": "", "x": ""}
STUDIO = {"youtube": "https://www.youtube.com/@incognitogeneration", "apple": "https://music.apple.com/us/artist/incognito-generation/1588064683", "x": "https://x.com/incoggeneration"}
SL_SUPPORT = "https://slicelife-api.156.67.216.187.sslip.io/support"   # no studio-domain equivalent yet (open item)
SL_PRIVACY = "https://slicelife-api.156.67.216.187.sslip.io/privacy"

ICON = {
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.05c.53-1 1.84-2.05 3.78-2.05 4.04 0 4.79 2.66 4.79 6.12V21h-4v-5.5c0-1.31-.02-3-1.83-3-1.83 0-2.11 1.43-2.11 2.9V21H9z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v9h4v-9h3l.5-4h-3.5V8.9c0-.6.4-.9 1-.9z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L1.9 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15.1V8.9l5.8 3.1z"/></svg>',
    "apple": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.7c0-2.3 1.9-3.4 2-3.5-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.15-2.8.85-3.5.85-.7 0-1.9-.83-3.1-.8-1.6.02-3 .93-3.8 2.36-1.6 2.8-.4 7 1.2 9.3.8 1.1 1.7 2.4 2.9 2.3 1.2-.05 1.6-.75 3-.75s1.8.75 3 .73c1.3-.02 2.1-1.14 2.8-2.27.9-1.3 1.3-2.6 1.3-2.65-.03-.01-2.5-.95-2.5-3.77zM14.2 5.9c.64-.78 1.07-1.85.95-2.9-.92.04-2.03.6-2.7 1.38-.6.68-1.12 1.77-.98 2.82 1.03.08 2.08-.52 2.73-1.3z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="3"/><path d="m22 7-10 6L2 7"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>',
    "play": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.14v13.72a1 1 0 0 0 1.52.85l10.8-6.86a1 1 0 0 0 0-1.7L9.52 4.29A1 1 0 0 0 8 5.14z"/></svg>',
    "higgsfield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 5v14M17 5v14M3 9.5h4M3 14.5h4M17 9.5h4M17 14.5h4"/></svg>',
    "down": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M5 13l7 7 7-7"/></svg>',
}
LABEL = {"linkedin": "LinkedIn", "instagram": "Instagram", "facebook": "Facebook", "x": "X", "youtube": "YouTube", "apple": "Apple Music", "higgsfield": "Higgsfield"}
GP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#34A853" d="M3.6 2.2 13.4 12l-9.8 9.8c-.4-.2-.6-.6-.6-1.1V3.3c0-.5.2-.9.6-1.1z"/><path fill="#FBBC04" d="m17 8.4-3.6 3.6 3.6 3.6 3.9-2.2c.8-.5.8-1.6 0-2.1z"/><path fill="#4285F4" d="M13.4 12 3.6 21.8c.3.2.8.2 1.2 0L17 15.6z"/><path fill="#EA4335" d="M3.6 2.2c.4-.2.9-.2 1.2 0L17 8.4 13.4 12z"/></svg>'


def social_links(d, who):
    return [f'<a href="{esc(u)}" target="_blank" rel="noopener" aria-label="{who} on {LABEL[k]}">{ICON[k]}</a>' for k, u in d.items() if u]


def socials(d, who, extra=()):
    items = social_links(d, who) + list(extra)
    return f'<div class="socials">{"".join(items)}</div>' if items else ""


def store_badges(sid):
    st = G.STORES.get(sid, {})
    out = ""
    if st.get("ios"): out += f'<a class="store" href="{st["ios"]}" target="_blank" rel="noopener">{ICON["apple"]}<span><small>Download on the</small>App Store</span></a>'
    if st.get("android"): out += f'<a class="store" href="{st["android"]}" target="_blank" rel="noopener">{GP}<span><small>Get it on</small>Google Play</span></a>'
    return f'<div class="stores">{out}</div>' if out else ""


def pic(src, alt="", w=None, h=None, webp=None, sizes="100vw", lazy=True, cls="", pos=None, high=False):
    """<picture> with a WebP srcset and the original file as the fallback. webp = [(url, width), ...]."""
    attrs = f' width="{w}" height="{h}"' if w else ""
    style = f' style="object-position:{pos}"' if pos else ""
    load = ' loading="lazy" decoding="async"' if lazy else (' fetchpriority="high"' if high else "")
    c = f' class="{cls}"' if cls else ""
    img = f'<img src="{src}" alt="{esc(alt)}"{attrs}{load}{style}{c}>'
    if not webp:
        return img
    ss = ", ".join(f"{u} {wd}w" for u, wd in webp)
    return f'<picture><source type="image/webp" srcset="{ss}" sizes="{sizes}">{img}</picture>'


def chip(status):
    cls, text = G.STATUS[status] if status in G.STATUS else ("plain", status)
    return f'<span class="chip {cls}">{text}</span>'


# ------------------------------------------------------------------ layout
NAV = [("Music", "/music/"), ("Games", "/games/"), ("Arena", "/arena/"), ("Films", "/films/"), ("Ventures", "/ventures/"), ("About", "/about/"), ("Contact", "/contact/")]
FONT_PRELOAD = ["/assets/ig/fonts/BonaNova-700-latin.woff2", "/assets/ig/fonts/GolosText-400-900-latin.woff2"]


def layout(path, title, desc, body, page, subnav="", head="", og=None, accent=None, index=True, ld=None):
    full = title if title.startswith("Incognito Generation") else f"{title} | Incognito Generation"
    nav = "".join(f'<li><a href="{h}">{n}</a></li>' for n, h in NAV)
    og = og or {"img": f"{DOMAIN}/assets/studio/img/og.jpg", "w": 1200, "h": 630, "alt": "Incognito Generation: independent music and game studio"}
    pre = "".join(f'<link rel="preload" href="{f}" as="font" type="font/woff2" crossorigin>' for f in FONT_PRELOAD)
    acc = f' data-accent="{accent}"' if accent else ""
    if ld:  # JSON-LD is a data block, not script: CSP script-src does not apply to it
        head += '\n<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
    foot_games = "".join(f'<li><a href="{G.GAMES[s]["href"]}">{esc(G.GAMES[s]["short"])}</a></li>' for s in G.ORDER)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="ig-layout" content="3">
<meta name="theme-color" content="#0c0b15">
<meta name="color-scheme" content="dark">
{f'<link rel="canonical" href="{DOMAIN}{path}">' if index else '<meta name="robots" content="noindex">'}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Incognito Generation">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{og['img']}">
<meta property="og:image:width" content="{og['w']}">
<meta property="og:image:height" content="{og['h']}">
<meta property="og:image:alt" content="{esc(og['alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og['img']}">
<link rel="icon" href="/assets/studio/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/studio/img/apple-touch-icon.png">
{pre}
<link rel="preconnect" href="https://is1-ssl.mzstatic.com">
<link rel="stylesheet" href="/assets/ig/ig.css">
<script src="/assets/ig/player.js" defer></script>
<script src="/assets/ig/ig.js" defer></script>{head}
</head>
<body data-page="{page}">
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="wrap bar">
  <a class="brand" href="/" aria-label="Incognito Generation home"><img src="{EMBLEM_SM}" alt="" width="30" height="30"><span>Incognito Generation</span></a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links" aria-label="Menu"><span></span><span></span></button>
  <ul id="nav-links">{nav}</ul>
</div></header>{subnav}
<main id="main"{acc}>
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <a class="mark" href="/" aria-label="Incognito Generation home"><img src="{EMBLEM_WEB}" alt="" width="104" height="104" loading="lazy" decoding="async"><span class="word">Incognito Generation</span></a>
    <p class="tagline">An independent music and game studio from Phnom Penh. Music since 2021, games ever since. Founded by Khidayotullo Salakhitdinov and Viacheslav Zhovtenko.</p>
    <div class="cols">
      <div><h2 class="fh">Write to us</h2><ul><li><a href="mailto:info@incognitogeneration.com">info@incognitogeneration.com</a></li><li><a href="/contact/">Contact form</a></li></ul>{socials(STUDIO, "Incognito Generation", social_links({"higgsfield": XIDIK["higgsfield"]}, "Khidayotullo Salakhitdinov"))}</div>
      <div><h2 class="fh">Music</h2><ul><li><a href="/music/">Albums and singles</a></li><li><a href="/music/#videos">Music videos</a></li><li><a href="/films/">Films</a></li><li><a href="{STUDIO['apple']}" target="_blank" rel="noopener">Apple Music</a></li><li><a href="{STUDIO['youtube']}" target="_blank" rel="noopener">YouTube</a></li></ul></div>
      <div><h2 class="fh">Games</h2><ul>{foot_games}</ul></div>
      <div><h2 class="fh">Studio</h2><ul><li><a href="/about/">About</a></li><li><a href="/ventures/">Ventures</a></li><li><a href="/press/">Press kit</a></li><li><a href="/finalstand/support.html">Final Stand support</a></li><li><a href="/slicing-life/#help">Slicing Life support</a></li></ul></div>
    </div>
    <p class="legal">&copy; 2026 Incognito Generation. All games, music and artwork are the property of Incognito Generation and their respective creators.</p>
  </div>
</footer>
</body>
</html>
"""


# ------------------------------------------------------------------ structured data (facts already on the site only)
ORG = {"@type": "Organization", "@id": f"{DOMAIN}/#org", "name": "Incognito Generation", "url": f"{DOMAIN}/",
       "logo": f"{DOMAIN}{EMBLEM}", "email": "info@incognitogeneration.com",
       "description": "Independent music and game studio from Phnom Penh. Music since 2021, games ever since.",
       "address": {"@type": "PostalAddress", "addressLocality": "Phnom Penh", "addressCountry": "KH"},
       "founder": [{"@id": f"{DOMAIN}/about/#xidik"}, {"@id": f"{DOMAIN}/about/#slava"}],
       "sameAs": [STUDIO["youtube"], STUDIO["apple"], STUDIO["x"]]}
PEOPLE = [{"@type": "Person", "@id": f"{DOMAIN}/about/#xidik", "name": "Khidayotullo Salakhitdinov", "alternateName": "Xidik",
           "jobTitle": "Co-founder, Incognito Generation", "worksFor": {"@id": f"{DOMAIN}/#org"}, "url": f"{DOMAIN}/about/#xidik",
           "image": f"{DOMAIN}/assets/ig/img/people/xidik.jpg", "sameAs": [u for u in XIDIK.values() if u]},
          {"@type": "Person", "@id": f"{DOMAIN}/about/#slava", "name": "Viacheslav Zhovtenko", "alternateName": "Slava",
           "jobTitle": "Co-founder, Incognito Generation", "worksFor": {"@id": f"{DOMAIN}/#org"}, "url": f"{DOMAIN}/about/#slava",
           "image": f"{DOMAIN}/assets/ig/img/people/slava.jpg", "sameAs": [u for u in SLAVA.values() if u]}]


def music_group():
    cat = json.loads((ROOT / "assets/studio/music.json").read_text())
    albums = [{"@type": "MusicAlbum", "name": r["title"], "datePublished": r.get("date") or r["year"], "numTracks": len(r["tracks"]), "url": r["apple"]}
              for r in cat["releases"] if not r["single"]]
    return {"@type": "MusicGroup", "@id": f"{DOMAIN}/music/#artist", "name": "Incognito Generation", "url": f"{DOMAIN}/music/",
            "genre": ["Drum and bass", "Hip-hop", "Downtempo", "Soundtrack"], "foundingDate": "2021",
            "sameAs": [STUDIO["apple"], STUDIO["youtube"]], "album": albums}


def video_game(sid):
    g = G.GAMES[sid]
    plat = re.sub(r"<[^>]+>", "", g["platforms"]).split(".")[0].split(":", 1)[-1].strip()
    d = {"@type": "VideoGame", "@id": f"{DOMAIN}{g['href'].split('#')[0]}#{sid}", "name": g["title"], "url": DOMAIN + g["href"],
         "description": g["line"], "gamePlatform": plat, "author": {"@id": f"{DOMAIN}/#org"}, "publisher": {"@id": f"{DOMAIN}/#org"}}
    if g.get("hero"):
        d["image"] = DOMAIN + g["hero"][0]
    st = G.STORES.get(sid, {})
    if st:
        d["sameAs"] = list(st.values())
    return d


def og_card(name, alt):
    return {"img": f"{DOMAIN}/assets/studio/img/og/{name}.jpg", "w": 1200, "h": 630, "alt": alt}


ORG_REF = {"@type": "Organization", "@id": f"{DOMAIN}/#org", "name": "Incognito Generation", "url": f"{DOMAIN}/"}


# ------------------------------------------------------------------ shared blocks
def waitlist_form():
    picks = "".join(f'<label class="pick"><input type="checkbox" name="games" value="{v}" data-title="{t}"><span><img src="{img}" alt="" width="44" height="44" loading="lazy" decoding="async"><b>{t}<small>{sub}</small></b></span></label>' for v, t, sub, img in G.WAITLIST)
    return f"""<form class="form panel" data-waitlist data-to="info@incognitogeneration.com" novalidate>
  <div class="field games-field"><span class="legend">Which games?</span><div class="picks">{picks}</div><span class="err">Pick at least one game.</span></div>
  <div class="two">
    <div class="field"><label for="wl-email">Email</label><input id="wl-email" name="email" type="email" autocomplete="email" required placeholder="you@example.com"><span class="err">We need a valid email address.</span></div>
    <div class="field"><label for="wl-name">Name <span class="muted">(optional)</span></label><input id="wl-name" name="name" autocomplete="name"></div>
  </div>
  <div class="field"><label for="wl-platform">Where do you play?</label><select id="wl-platform" name="platform"><option>Any</option><option>iPhone or iPad</option><option>Android</option><option>Windows PC</option><option>Mac</option><option>Browser</option></select></div>
  <input class="honey" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="btn-row"><button class="btn" type="submit">Join the waitlist</button></div>
  <p class="muted" style="font-size:var(--fs-label)">We only email you about the games you pick. Unsubscribe any time by replying.</p>
  <div class="form-status" role="status" tabindex="-1"></div>
</form>"""


def record(label="emblem", size=None, cls=""):
    inner = f'<img src="{EMBLEM_WEB}" alt="" width="236" height="236"{" data-now-art" if label == "now" else ""}>'
    st = f' style="--size:{size}"' if size else ""
    return f'<div class="record {cls}"{st} aria-hidden="true"><canvas class="record-ring" width="720" height="720"></canvas><div class="record-disc"><div class="record-label">{inner}</div></div></div>'


def facts(items):
    return '<div class="facts">' + "".join(f'<div><b>{n}</b><span>{esc(t)}</span></div>' for n, t in items) + "</div>"


def shot_webp(u):
    """Slicing Life screenshots have 320 and 645 px WebP siblings (assets/screens/N-320.webp)."""
    return [(u.replace(".jpg", "-320.webp"), 320), (u.replace(".jpg", "-645.webp"), 645)] if u.startswith("/assets/screens/") else None


def device_phones(shots, cls=""):
    return '<div class="phones">' + "".join(f'<div class="phone {cls}">{pic(u, a, w, h, webp=shot_webp(u), sizes="(max-width: 640px) 30vw, 300px")}</div>' for u, a, w, h in shots) + "</div>"


def champ_pic(u, a):
    """Final Stand champions: 900 px JPEG fallback, 360/540 px WebP (shown at 130-180 px)."""
    return pic(u, a, 480, 640, webp=[(u.replace(".jpg", "-360.webp"), 360), (u.replace(".jpg", "-540.webp"), 540)], sizes="(max-width: 640px) 44vw, 180px")


def browser(src, alt, url, webp=None, w=1440, h=900, cls="", lazy=True):
    return f'<div class="browser {cls}"><div class="chrome" aria-hidden="true"><i></i><i></i><i></i><span>{esc(url)}</span></div>{pic(src, alt, w, h, webp=webp, sizes="(max-width: 900px) 92vw, 640px", lazy=lazy)}</div>'


# ------------------------------------------------------------------ home
def page_home():
    worlds = [("studio", "/assets/ig/img/hero/studio-key.jpg", [("/assets/ig/img/hero/studio-key-600.webp", 600), ("/assets/ig/img/hero/studio-key.webp", 1200)], "Music and games, made in house", "60% 50%"),
              ("final-stand", "/assets/studio/img/games/final-stand/key-art.jpg", [("/assets/studio/img/games/final-stand/key-art-900.webp", 900), ("/assets/studio/img/games/final-stand/key-art-1600.webp", 1600)], "Final Stand: Heart of the Grove", "50% 50%"),
              ("krai", "/assets/ig/img/krai/kyiv-central-square-900.webp", None, "K.R.A.I: Kyiv, 2126", "60% 50%"),
              ("little-secrets", "/assets/studio/img/games/little-secrets/hero-library.jpg", [("/assets/studio/img/games/little-secrets/hero-library-900.webp", 900)], "Little Secrets: a hidden-object mystery", "50% 60%"),
              ("pose-runner", "/assets/studio/img/games/pose-runner/gameplay-neon-tokyo.jpg", [("/assets/studio/img/games/pose-runner/gameplay-neon-tokyo-1200.webp", 1200)], "Pose Runner: Neon Tokyo", "50% 50%")]
    poster_imgs = "".join(
        pic(src, "", 1200, 750, webp=wp, sizes="(max-width: 960px) 76vw, 480px", lazy=i > 0, cls=("on" if i == 0 else ""), pos=pos, high=i == 0).replace("<img ", f'<img data-name="{esc(name)}" ', 1)
        for i, (sid, src, wp, name, pos) in enumerate(worlds))
    others = ["elemental-arena", "slicing-life", "springbound", "krai", "little-secrets", "pose-runner"]
    world_cards = "".join(f"""<a class="world" href="{G.GAMES[s]['href']}" data-reveal data-accent="{s}">
      <div class="plate {"" if s in ("elemental-arena", "pose-runner") else "grade "}r-16x10">{pic(G.GAMES[s]['card'][0], "", 800, 500, webp=G.GAMES[s]['card'][1], sizes="(max-width: 560px) 92vw, (max-width: 900px) 46vw, 380px", pos=G.GAMES[s]['card'][2])}</div>
      <div class="meta"><h3>{esc(G.GAMES[s]['short'])}</h3>{chip(G.GAMES[s]['status'])}</div>
      <p>{esc(G.GAMES[s]['line'])}</p></a>""" for s in others)
    fs = G.GAMES["final-stand"]
    body = f"""
<section class="hero home">
  <div class="wrap hero-grid">
    <div>
      <h1 data-load style="--d:0">An independent music and game studio.</h1>
      <p class="lede" data-load style="--d:1">Incognito Generation started with music in 2021: four albums and twelve singles so far, all written and produced by Slava. Then came the games, for phones, PC and the living room. Founded by Khidayotullo Salakhitdinov and Viacheslav Zhovtenko.</p>
      <div class="btn-row" data-load style="--d:2">
        <button class="btn" data-play-all data-label="Play our music">{ICON['play']}<span class="lab">Play our music</span></button>
        <a class="btn ghost" href="/games/">Explore the games</a>
      </div>
    </div>
    <div class="poster-stage">
      <figure class="poster" data-cycle data-load="fade" style="--d:1">{poster_imgs}<figcaption class="cap"><span class="label">Now showing</span><b data-cycle-cap>{esc(worlds[0][3])}</b></figcaption></figure>
      {record("emblem").replace('class="record "', 'class="record" data-load="slide" style="--d:4"')}
    </div>
  </div>
</section>

<section class="sec band deep" aria-labelledby="music-h">
  <div class="wrap split wide-right">
    <div>
      <h2 id="music-h">Four albums. Twelve singles.</h2>
      <p class="lede" style="margin:20px 0 28px">Drum and bass, hip-hop, downtempo and cinematic soundtracks, released since 2021. Press play and the player follows you from page to page.</p>
      <div class="btn-row"><button class="btn" data-play-all data-label="Shuffle everything">{ICON['play']}<span class="lab">Shuffle everything</span></button><a class="btn ghost" href="/music/">All music</a></div>
    </div>
    <div class="covers two" data-covers="4" data-reveal></div>
  </div>
</section>

<section class="sec" aria-labelledby="games-h" style="padding-bottom:0">
  <div class="wrap"><div class="head">
    <h2 id="games-h">Seven games, made in house.</h2>
    <p class="lede">Two games out now, one in beta, an award-winning voice game and more in the workshop. Every one designed, coded, drawn and scored in house.</p>
  </div></div>
</section>
<section class="bleed" data-accent="final-stand" aria-labelledby="fs-h">
  {pic(fs['hero'][0], fs['hero'][3], 1600, 740, webp=fs['hero'][1], sizes="100vw")}
  <div class="wrap">
    <div class="chapter-meta">{chip(fs['status'])}<span class="label" style="color:var(--ink-2)">Hero defense for one to five players</span></div>
    <h2 id="fs-h">Final Stand: Heart of the Grove</h2>
    <p class="lede" style="margin:16px 0 26px;color:var(--ink)">{fs['paras'][0]}</p>
    <div class="btn-row"><a class="btn" href="/games/?wl=final-stand#waitlist">Join the beta</a><a class="btn ghost" href="/finalstand/">About the game</a></div>
  </div>
</section>
<section class="sec" style="padding-top:clamp(48px,6vw,80px)">
  <div class="wrap worlds">{world_cards}</div>
</section>

<section class="sec flush" aria-labelledby="now-h">
  <div class="wrap split top">
    <div><h2 id="now-h">Play them today.</h2><p class="lede" style="margin-top:16px">Two games are in the stores now. The rest have waitlists: pick the ones you want and we will tell you when they open.</p></div>
    <ul class="index-list">
      <li><div class="row"><img class="ic" src="/assets/icon-192.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div><b>Slicing Life</b><span class="sub">Cut the shape, dodge the hazards, 100 levels deep.</span><div style="margin-top:12px">{store_badges("slicing-life")}</div></div><span></span></div></li>
      <li><div class="row"><img class="ic" src="/assets/studio/img/games/springbound/icon-128.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div><b>Springbound</b><span class="sub">Aim, launch, land and keep climbing.</span><div style="margin-top:12px">{store_badges("springbound")}</div></div><span></span></div></li>
      <li><a href="/games/#waitlist"><img class="ic" src="/assets/studio/img/games/final-stand/app-icon-128.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><span><b>Join a waitlist</b><span class="sub">Final Stand beta, the Elemental Arena puck, Little Secrets, Pose Runner and K.R.A.I.</span></span>{ICON['arrow'].replace('<svg', '<svg class="arr"')}</a></li>
    </ul>
  </div>
</section>

<section class="sec flush" aria-labelledby="films-h">
  <div class="wrap split">
    <div>
      <p class="label">Films</p>
      <h2 id="films-h" style="margin-top:10px">AI short films.</h2>
      <p class="lede" style="margin:16px 0 28px">Two-minute shorts made for the Higgsfield Weekly Creative Challenge. Latest: {esc(FILMS[0][1])}.</p>
      <div class="btn-row"><a class="btn" href="/films/">See all films {ICON['arrow']}</a></div>
    </div>
    <div class="videos one"><div class="vid">{yt_box(FILMS[0][0], FILMS[0][1])}<div class="cap"><b>{esc(FILMS[0][1])}</b><span>Made with {esc(FILMS[0][4])}</span></div></div></div>
  </div>
</section>

<section class="sec band raised" aria-labelledby="founders-h">
  <div class="wrap">
    <div class="head"><h2 id="founders-h">Two founders, one studio.</h2><p>Each also runs a company of his own.</p></div>
    <div class="founders">
      <article class="founder" data-reveal>
        <div class="portrait">{pic("/assets/ig/img/people/xidik.jpg", "Khidayotullo Salakhitdinov", 900, 1157, webp=[("/assets/ig/img/people/xidik-720.webp", 720)], sizes="220px")}</div>
        <div><h3>Khidayotullo Salakhitdinov</h3><p class="role">Co-founder · Games and engineering · Founder and CEO, PharmKulen</p>
          <p>Builds the studio's games end to end, from prototype to store page. Built Elemental Arena, the Robotics &amp; Physical AI track winner at Agentic AI Build Week 2026, and Final Stand on his own.</p>
          <a class="arrow-link" href="/about/#xidik">Read more {ICON['arrow']}</a></div>
      </article>
      <article class="founder" data-reveal>
        <div class="portrait">{pic("/assets/ig/img/people/slava.jpg", "Viacheslav Zhovtenko", 900, 900, webp=[("/assets/ig/img/people/slava-720.webp", 720)], sizes="220px", pos="40% 35%")}</div>
        <div><h3>Viacheslav Zhovtenko</h3><p class="role">Co-founder · Music and characters · Founder and CEO, MiyZapis</p>
          <p>Wrote all of the studio's music, every album and single since 2021, helps design and animate the characters, and is building K.R.A.I.</p>
          <a class="arrow-link" href="/about/#slava">Read more {ICON['arrow']}</a></div>
      </article>
    </div>
  </div>
</section>

<section class="sec band plum" aria-labelledby="touch-h">
  <div class="wrap split">
    <h2 id="touch-h">Have a game, a track or a story for us?</h2>
    <div><p class="lede" style="margin-bottom:24px">Publishing, press, partnerships, music licensing or player support. We read every message.</p><a class="btn" href="/contact/">Write to us {ICON['arrow']}</a></div>
  </div>
</section>"""
    return layout("/", "Incognito Generation | Independent music and games", "Incognito Generation is an independent music and game studio: four albums and twelve singles since 2021, and the games Final Stand, Elemental Arena, Slicing Life, Springbound, K.R.A.I, Little Secrets and Pose Runner.", body, "home",
                  head='\n<link rel="preload" as="image" type="image/webp" href="/assets/studio/img/games/final-stand/key-art-900.webp">', ld=[ORG, music_group()])


# ------------------------------------------------------------------ games
def chapter(sid, flip):
    g = G.GAMES[sid]
    btns = g["buttons"]
    if sid in G.STORES:
        btns = store_badges(sid) + g["buttons"]
    text = f"""<div class="chapter" data-accent="{sid}">
      <div class="chapter-meta">{chip(g['status'])}</div>
      <h2 id="{sid}-h">{esc(g['title'])}</h2>
      <p class="tag">{g['tag']}</p>
      <div class="prose">{"".join(f"<p>{p}</p>" for p in g['paras'])}</div>
      {facts(g['facts']) if g['facts'] else '<div style="height:20px"></div>'}
      <p class="platforms">{g['platforms']}</p>
      <div class="btn-row">{btns}</div>
    </div>"""
    media = g["media"]()
    return f"""
<section class="sec" id="{sid}" data-accent="{sid}" aria-labelledby="{sid}-h">
  <div class="wrap split {"flip" if flip else ""} {g.get('split', '')}">
    <div data-reveal="plate">{media}</div>
    {text}
  </div>
</section>"""


def page_games():
    fs, kr = G.GAMES["final-stand"], G.GAMES["krai"]
    idx = "".join(f'<li><a href="#{s}" style="grid-template-columns:1fr auto"><span><b>{esc(G.GAMES[s]["short"])}</b><span class="sub">{esc(G.GAMES[s]["line"])}</span></span>{chip(G.GAMES[s]["status"])}</a></li>' for i, s in enumerate(G.ORDER))
    champs = "".join(f'<figure>{champ_pic(u, a)}<figcaption><b>{n}</b><span>{d}</span></figcaption></figure>'.replace("<img ", '<img class="r-3x4" style="border-radius:8px;width:100%;object-fit:cover" ', 1) for n, d, u, a in G.CHAMPIONS)
    fs_btns = fs["buttons"]
    body = f"""
<section class="hero">
  <div class="wrap split top">
    <div>
      <h1 data-load style="--d:0">Seven games, one studio.</h1>
      <p class="lede" data-load style="--d:1">From one-thumb arcade games to five-player hero defense, a voice-battle game and a tactical MMORPG set in Kyiv. Here is everything that is out, in beta and in the workshop.</p>
    </div>
    <ol class="index-list" data-load style="--d:2;list-style:none">{idx}</ol>
  </div>
</section>

<section class="bleed" id="final-stand" data-accent="final-stand" aria-labelledby="final-stand-h">
  {pic(fs['hero'][0], fs['hero'][3], 1600, 740, webp=fs['hero'][1], sizes="100vw")}
  <div class="wrap"><div class="chapter-meta">{chip(fs['status'])}</div><h2 id="final-stand-h">{esc(fs['title'])}</h2><p class="tag" style="font-family:var(--display);font-style:italic;font-size:clamp(1.25rem,1rem + .8vw,1.625rem);color:var(--accent);margin-top:10px">{fs['tag']}</p></div>
</section>
<section class="sec" data-accent="final-stand" style="padding-top:clamp(40px,5vw,64px)">
  <div class="wrap split top">
    <div class="chapter">
      <div class="prose">{"".join(f"<p>{p}</p>" for p in fs['paras'])}</div>
      {facts(fs['facts'])}
      <p class="platforms">{fs['platforms']}</p>
      <div class="btn-row">{fs_btns}</div>
    </div>
    <div><p class="label" style="margin-bottom:14px">Four of the champions</p><div class="champions">{champs}</div></div>
  </div>
</section>
{chapter("elemental-arena", False)}
<div class="band deep">{chapter("slicing-life", True)}</div>
{chapter("springbound", False)}

<section class="bleed" id="krai" data-accent="krai" aria-labelledby="krai-h">
  {pic(kr['hero'][0], kr['hero'][3], 1920, 1080, webp=kr['hero'][1], sizes="100vw")}
  <div class="wrap"><div class="chapter-meta">{chip(kr['status'])}</div><h2 id="krai-h">K.R.A.I</h2><p class="tag" style="font-family:var(--display);font-style:italic;font-size:clamp(1.25rem,1rem + .8vw,1.625rem);color:var(--accent);margin-top:10px">{kr['tag']}</p></div>
</section>
<section class="sec" data-accent="krai" style="padding-top:clamp(40px,5vw,64px)">
  <div class="wrap split top">
    <div class="chapter">
      <div class="prose">{"".join(f"<p>{p}</p>" for p in kr['paras'])}</div>
      {facts(kr['facts'])}
      <p class="platforms">{kr['platforms']}</p>
      <div class="btn-row">{kr['buttons']}</div>
    </div>
    <div>{kr['media']()}</div>
  </div>
</section>
<div class="band raised">{chapter("little-secrets", True)}</div>
{chapter("pose-runner", False)}

<section class="sec band deep" id="waitlist" aria-labelledby="wl-h">
  <div class="wrap split top">
    <div>
      <h2 id="wl-h">Be first to play.</h2>
      <p class="lede" style="margin:18px 0 32px">Pick the games you want and we will email you when there is a beta, a playtest or a launch. Games that are already out are in the stores.</p>
      <ul class="index-list">
        <li><div class="row"><img class="ic" src="/assets/icon-192.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div><b>Slicing Life</b><span class="sub">Out now on iOS and Android</span><div style="margin-top:12px">{store_badges("slicing-life")}</div></div><span></span></div></li>
        <li><div class="row"><img class="ic" src="/assets/studio/img/games/springbound/icon-128.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div><b>Springbound</b><span class="sub">Out now on iOS, Android coming</span><div style="margin-top:12px">{store_badges("springbound")}</div></div><span></span></div></li>
      </ul>
    </div>
    {waitlist_form()}
  </div>
</section>

<section class="sec tight" id="little-wanderers" aria-labelledby="lw-h">
  <div class="wrap split">
    <div><p class="label">Where the games started</p><h2 id="lw-h" style="margin-top:10px">Little Wanderers Flights</h2></div>
    <div><p class="lede" style="margin-bottom:24px">Our first game, released on the App Store and Google Play, with a single of the same name.</p>
      <div class="btn-row"><a class="btn" href="https://www.youtube.com/watch?v=cWHMvQbmDWI" target="_blank" rel="noopener">{ICON['play']} Watch the trailer</a><a class="btn ghost" href="/music/">Hear the theme</a></div></div>
  </div>
</section>"""
    return layout("/games/", "Games", "Final Stand: Heart of the Grove, Elemental Arena, Slicing Life, Springbound, K.R.A.I, Little Secrets and Pose Runner, the games of Incognito Generation.", body, "games",
                  og=og_card("games", "Incognito Generation games: Final Stand key art"), ld=[ORG_REF] + [video_game(s) for s in G.ORDER])


# ------------------------------------------------------------------ music
def page_music():
    body = f"""
<section class="hero" style="background:radial-gradient(110% 80% at 80% 10%, var(--midnight) 0%, transparent 60%)">
  <div class="wrap hero-grid">
    <div>
      <h1 data-load style="--d:0">Press play.<br>Keep browsing.</h1>
      <p class="lede" data-load style="--d:1">Four albums and twelve singles since 2021, all written and produced by Slava: drum and bass, hip-hop, downtempo and cinematic soundtracks. The player stays with you on every page.</p>
      <div class="btn-row" data-load style="--d:2"><button class="btn" data-play-all data-label="Shuffle everything">{ICON['play']}<span class="lab">Shuffle everything</span></button><a class="btn ghost" href="{STUDIO['apple']}" target="_blank" rel="noopener">{ICON['apple']} Apple Music</a><a class="btn ghost" href="{STUDIO['youtube']}" target="_blank" rel="noopener">{ICON['youtube']} YouTube</a></div>
      <p class="statline" data-load style="--d:3;margin-top:36px"><span><b>4</b>albums</span><span><b data-count-tracks>54</b>tracks</span><span><b>30+</b>videos</span><span><b>2021</b>first release</span></p>
    </div>
    <div data-load="fade" style="--d:2;display:grid;place-items:center">{record("now", "min(460px, 82vw)")}</div>
  </div>
</section>
<section class="sec band deep" aria-labelledby="albums-h">
  <div class="wrap"><div class="head"><h2 id="albums-h">Albums</h2><p>Click a cover to hear its 30-second previews. The disc in the corner opens the full-screen player.</p></div><div class="albums-list" data-albums></div></div>
</section>
<section class="sec" aria-labelledby="singles-h">
  <div class="wrap"><div class="head"><h2 id="singles-h">Singles</h2></div><div class="singles" data-singles></div></div>
</section>
<section class="sec flush" id="videos" aria-labelledby="videos-h">
  <div class="wrap"><div class="head"><h2 id="videos-h">Music videos</h2><p>Start a video and keep scrolling: it moves to the corner so you can browse while it plays.</p></div>
    <div class="videos" data-videos="6"></div>
    <div style="margin-top:28px"><button class="btn ghost" data-more-videos hidden>{ICON['down']}<span>Show all videos</span></button></div>
  </div>
</section>"""
    return layout("/music/", "Music", "Albums, singles and music videos by Incognito Generation. Play the whole catalogue right here.", body, "music", ld=[ORG_REF, music_group()])


# ------------------------------------------------------------------ films (the owner's copy, verbatim)
# (youtube id, title, year, description, made with, challenge, upload date)
FILMS = [
    ("NsFzv5_rrYA", "Next Stop: You", "2026", "She calls from a train to St. Moritz, eight hours away. He has eight hours to be on the platform before her.",
     "Seedance 2.5 in Higgsfield Cinema Studio", 'WCC #7 "Before They Meet"', "2026-12-13"),
    ("NXS-qj4DDpQ", "One Patch of Sky", "2026", "One window on one patch of space, and everything that ever happens in it: two asteroids collide, a world and its Moon are born, life spreads, cities light the night side. The camera never moves.",
     "Seedance 2.5 in Higgsfield Cinema Studio", 'WCC #6 "The Fixed Frame"', "2026-12-12"),
    ("AVwbxtm_t_k", "Mission: Ballerina", "2026", "A toymaker can't fix a broken music box and goes home. That night its little wooden ballerina wakes up and sets out across the dark shop to find the missing gear herself. A wordless stop-motion style short.",
     "Higgsfield", 'WCC #4 "Without a Word"', "2026-12-09"),
    ("SBBXN2UvbWc", "Three Minutes", "2026", "An ordinary evening, an emergency alert, and three minutes left: one family's last moment, covered from twelve places.",
     "Higgsfield", "WCC #3", "2026-12-07"),
]
FILMS_FAQ = [
    ("What are these films?", "AI short films of about two minutes each, made for the Higgsfield Weekly Creative Challenge and published on the Incognito Generation YouTube channel."),
    ("How are they made?", "Character sheets, key frames and video are generated on Higgsfield, then cut and graded by hand."),
    ("Who makes them?", "Khidayotullo Salakhitdinov, founder of Incognito Generation, in Phnom Penh."),
]
HIGGSFIELD = "https://higgsfield.ai/@xidik"


def yt_box(yid, title):
    """The redesign's lite YouTube embed (ig.js swaps in the youtube-nocookie iframe on click)."""
    return (f'<div class="box"><img src="https://i.ytimg.com/vi/{yid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">'
            f'<button data-yt="{yid}" aria-label="Play video: {esc(title)}"><span>{ICON["play"]}</span></button></div>')


def films_ld():
    org = {"@type": "Organization", "name": "Incognito Generation", "url": f"{DOMAIN}/"}
    items = [{"@type": "ListItem", "position": i + 1, "item": {
        "@type": "VideoObject", "name": t, "description": d, "thumbnailUrl": f"https://i.ytimg.com/vi/{y}/maxresdefault.jpg", "uploadDate": up,
        "embedUrl": f"https://www.youtube.com/embed/{y}", "contentUrl": f"https://www.youtube.com/watch?v={y}", "duration": "PT2M",
        "creator": {"@type": "Person", "name": "Khidayotullo Salakhitdinov"}, "publisher": org}} for i, (y, t, yr, d, m, c, up) in enumerate(FILMS)]
    faq = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FILMS_FAQ]
    return [{"@type": "ItemList", "name": "Films by Incognito Generation", "itemListElement": items}, {"@type": "FAQPage", "mainEntity": faq}]


def page_films():
    cards = "".join(f"""
    <article class="vid film">{yt_box(y, t)}
      <div class="cap"><h2>{esc(t)} <span>({yr})</span></h2><p>{esc(d)}</p><p class="made">Made with: {esc(m)}</p><p class="made">Challenge: {esc(c)}</p><a class="arrow-link" href="https://youtu.be/{y}" target="_blank" rel="noopener">Watch on YouTube {ICON['arrow']}</a></div>
    </article>""" for y, t, yr, d, m, c, up in FILMS)
    faq = "".join(f'<li><div class="row"><div><h3>{esc(q)}</h3><p class="sub">{esc(a)}</p></div></div></li>' for q, a in FILMS_FAQ)
    body = f"""
<section class="hero">
  <div class="wrap">
    <p class="label" data-load>AI short films</p>
    <h1 data-load style="--d:1;margin-top:12px">Films</h1>
    <p class="lede" data-load style="--d:2;max-width:64ch">AI short films by Khidayotullo Salakhitdinov and Incognito Generation, made for the Higgsfield Weekly Creative Challenge. Each one runs about two minutes. Newest first.</p>
  </div>
</section>
<section class="sec flush" id="films" aria-label="Films">
  <div class="wrap"><div class="videos films-grid">{cards}
  </div></div>
</section>
<section class="sec tight band deep" aria-labelledby="more-h">
  <div class="wrap split wide-right">
    <div><p class="label">More</p><h2 id="more-h" style="margin-top:10px">Find the rest.</h2></div>
    <div class="btn-row"><a class="btn" href="{STUDIO['youtube']}" target="_blank" rel="noopener">All films on YouTube {ICON['arrow']}</a><a class="btn ghost" href="{HIGGSFIELD}" target="_blank" rel="noopener">Projects and prompts on Higgsfield {ICON['arrow']}</a></div>
  </div>
</section>
<section class="sec" id="faq" aria-labelledby="faq-h">
  <div class="wrap split top">
    <div><p class="label">Questions</p><h2 id="faq-h" style="margin-top:10px">About the films.</h2></div>
    <ul class="index-list faq">{faq}</ul>
  </div>
</section>"""
    return layout("/films/", "Films", "AI short films by Khidayotullo Salakhitdinov of Incognito Generation, made for the Higgsfield Weekly Creative Challenge. Watch all four here.", body, "films",
                  head='\n<link rel="preconnect" href="https://i.ytimg.com">',
                  og={"img": f"https://i.ytimg.com/vi/{FILMS[0][0]}/maxresdefault.jpg", "w": 1280, "h": 720, "alt": f"{FILMS[0][1]}, the latest film from Incognito Generation"},
                  ld=[ORG_REF] + films_ld())



# ------------------------------------------------------------------ about
ACH = [
    ("2026", "ASEAN Outstanding Visionary Leader Award", "Presented by G 1% Cambodia."),
    ("2026", "Best Startup 2026", "PharmKulen, at the Cambodia Entrepreneur Showcase by Khmer Enterprise and 2080 Ventures."),
    ("2026", "Supernova Pitch Competition semi-finalist", "PharmKulen at GITEX AI Asia, Singapore."),
    ("2026", "Echelon Asia Summit", "Pitched PharmKulen at Echelon Asia Summit 2026."),
    ("2026", "NVIDIA Inception, Plug and Play, Claude for Startups", "PharmKulen joined NVIDIA Inception, the Plug and Play Cambodia accelerator and Anthropic's Claude for Startups programme."),
    ("Earlier", "First game shipped", "Little Wanderers Flights released on the App Store and Google Play."),
]


def page_about():
    tl = "".join(f'<li><em>{y}</em><div><b>{esc(t)}</b><span>{esc(d)}</span></div></li>' for y, t, d in ACH)
    body = f"""
<section class="hero">
  <div class="wrap">
    <h1 data-load style="--d:0;max-width:18ch">Two founders. Games, music, and companies of their own.</h1>
    <p class="lede" data-load style="--d:1;max-width:66ch">Incognito Generation started with music: Inauguration came out in 2021, followed by Samurai Spirit, Macabre Life, Koi No Hajimari and a run of singles. Then came the games. Little Wanderers Flights was the first. Today the studio has two games in stores, a hero-defense game in beta, an award-winning voice game and more in the workshop. Everything is made in house: design, code, art, animation and sound.</p>
    <p class="statline" data-load style="--d:2;margin-top:36px"><span><b>7</b>games out, in beta or in development</span><span><b>4</b>albums</span><span><b>54</b>tracks</span><span><b>2021</b>first release</span></p>
  </div>
</section>

<section class="sec band raised" id="xidik" aria-labelledby="xidik-h">
  <div class="wrap person">
    <div class="portrait" data-reveal="plate">{pic("/assets/ig/img/people/xidik.jpg", "Khidayotullo Salakhitdinov", 900, 1157, webp=[("/assets/ig/img/people/xidik-720.webp", 720)], sizes="(max-width: 860px) 360px, 380px")}</div>
    <div>
      <h2 id="xidik-h">Khidayotullo Salakhitdinov</h2>
      <p class="role">Co-founder, Incognito Generation · Founder and CEO, PharmKulen</p>
      <div class="prose">
        <p>Known as Xidik. Co-founded Incognito Generation and builds its games end to end, from the first prototype and gameplay code to art direction and the store page. He built Elemental Arena, the voice-battle game that won the Robotics &amp; Physical AI track at Agentic AI Build Week 2026, and is building Final Stand on his own.</p>
        <p>He is also the founder and CEO of <a href="/ventures/#pharmkulen">PharmKulen</a>, Cambodia's medicine search and pharmacy management platform. A software engineer who has lived in Cambodia for more than 18 years, he works in English, Russian, Uzbek and Chinese and is based in Phnom Penh.</p>
      </div>
      {socials(XIDIK, "Khidayotullo Salakhitdinov")}
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="ach-h">
  <div class="wrap">
    <h2 id="ach-h" style="margin-bottom:28px">Recognition</h2>
    <div class="feature-award" data-reveal>
      <span class="yr">1st</span>
      <div><h3>Winner, Robotics &amp; Physical AI track</h3><p class="prose" style="margin-top:10px">Agentic AI Build Week 2026, Ho Chi Minh City, the largest buildathon held in ASEAN (3,000+ builders, 400+ projects), with Elemental Arena. Covered by Nhân Dân and VietnamPlus.</p></div>
    </div>
    <ol class="timeline">{tl}</ol>
  </div>
</section>

<section class="sec band raised" id="slava" aria-labelledby="slava-h">
  <div class="wrap person flip">
    <div class="portrait" data-reveal="plate">{pic("/assets/ig/img/people/slava.jpg", "Viacheslav Zhovtenko", 900, 900, webp=[("/assets/ig/img/people/slava-720.webp", 720)], sizes="(max-width: 860px) 360px, 380px", pos="40% 35%")}</div>
    <div>
      <h2 id="slava-h">Viacheslav Zhovtenko</h2>
      <p class="role">Co-founder, Incognito Generation · Founder and CEO, MiyZapis</p>
      <div class="prose">
        <p>Known as Slava. Co-founded Incognito Generation and wrote all of its music, every album and single since Inauguration in 2021. He also helps design and animate the studio's characters. Originally from Ukraine.</p>
        <p>He is the founder and CEO of <a href="/ventures/#miyzapis">MiyZapis</a>, a booking marketplace and business platform for appointment-based services, and is developing <a href="/games/#krai">K.R.A.I</a>, a tactical MMORPG set in Kyiv in 2126.</p>
      </div>
      <ul class="ticks"><li>Composer and producer of all Incognito Generation music</li><li>Character design and animation</li><li>Founder and CEO of MiyZapis</li><li>Creator of K.R.A.I, in development</li></ul>
      {socials(SLAVA, "Viacheslav Zhovtenko")}
    </div>
  </div>
</section>"""
    return layout("/about/", "About", "Incognito Generation was founded by Khidayotullo Salakhitdinov (founder and CEO of PharmKulen) and Viacheslav Zhovtenko (founder and CEO of MiyZapis).", body, "about", ld=[ORG_REF] + PEOPLE)


# ------------------------------------------------------------------ ventures
def page_ventures():
    body = f"""
<section class="hero">
  <div class="wrap">
    <h1 data-load style="--d:0">Beyond games: the founders' companies.</h1>
    <p class="lede" data-load style="--d:1">Each founder also runs a company of his own. Same habit as the studio: design it, build it, ship it.</p>
  </div>
</section>

<section class="sec flush" id="miyzapis" aria-labelledby="mz-h">
  <div class="wrap split wide-left">
    <div class="duo" data-reveal="plate">
      {browser("/assets/ig/img/miyzapis/landing-desktop.webp", "The MiyZapis home page", "miyzapis.com")}
      <div class="phone">{pic("/assets/ig/img/miyzapis/landing-mobile.webp", "MiyZapis on a phone", 780, 1688)}</div>
    </div>
    <div>
      <span class="logo-chip"><img src="/assets/ig/img/miyzapis/miyzapis_logo.png" alt="MiyZapis" width="36" height="36" loading="lazy" decoding="async"></span>
      <div class="chapter-meta"><span class="chip live">Live</span><span class="muted" style="font-size:var(--fs-small)">Founded by Viacheslav Zhovtenko</span></div>
      <h2 id="mz-h">MiyZapis</h2>
      <p class="it" style="font-size:1.5rem;color:var(--violet);margin:6px 0 16px">Book a specialist in one conversation</p>
      <p class="prose">A booking marketplace and business platform for appointment-based services. Customers search for a specialist, or simply describe what they need to an AI concierge that checks live availability and books. Specialists and salons run their whole day on the same system: calendar, clients, loyalty, staff, stock, payroll and accounting.</p>
      <ul class="ticks"><li>Marketplace with live availability from real calendars</li><li>AI concierge that searches, checks and books in Ukrainian, English or Russian</li><li>Loyalty, gift cards and memberships</li><li>CRM, HR, payroll, inventory and accounting for salons</li><li>Web app, mobile app and Telegram mini-app</li></ul>
      <div class="btn-row"><a class="btn" href="https://miyzapis.com" target="_blank" rel="noopener">Visit miyzapis.com {ICON['arrow']}</a></div>
    </div>
  </div>
</section>

<section class="sec band raised" id="pharmkulen" aria-labelledby="pk-h">
  <div class="wrap split wide-left flip">
    <div data-reveal="plate">
      {browser("/assets/ig/img/pharmkulen/search.jpg", "PharmKulen medicine search results", "pharmkulen.com", webp=[("/assets/ig/img/pharmkulen/search-1440.webp", 1440)], w=1440, h=810, cls="r169")}
      <div class="shots" style="--n:2">{browser("/assets/ig/img/pharmkulen/ai.jpg", "PharmKulen AI sales and inventory coach", "pharmkulen.com", webp=[("/assets/ig/img/pharmkulen/ai-1440.webp", 1440)], w=1440, h=810, cls="r169")}{browser("/assets/ig/img/pharmkulen/map.jpg", "PharmKulen pharmacy map", "pharmkulen.com", webp=[("/assets/ig/img/pharmkulen/map-1440.webp", 1440)], w=1440, h=810, cls="r169")}</div>
    </div>
    <div>
      <span class="logo-chip"><img src="/assets/ig/img/pharmkulen/logo.png" alt="PharmKulen" width="93" height="36" loading="lazy" decoding="async"></span>
      <div class="chapter-meta"><span class="chip live">Live in Cambodia</span><span class="muted" style="font-size:var(--fs-small)">Founded by Khidayotullo Salakhitdinov</span></div>
      <h2 id="pk-h">PharmKulen</h2>
      <p class="it" style="font-size:1.5rem;color:var(--violet);margin:6px 0 16px">Find any medicine at a licensed pharmacy near you</p>
      <p class="prose">Cambodia's medicine search and pharmacy management platform. Patients type or photograph a medicine, in Khmer or English, and see which licensed pharmacies nearby have it in stock and at what price, then reserve it and pay by KHQR. Pharmacies run inventory, point of sale, expiry alerts and AI sales analytics on PharmKulen, and their live shelf data powers the search.</p>
      {facts([("49", "pharmacies digitised"), ("31,000+", "medicines catalogued"), ("6", "languages")])}
      <p class="platforms">Best Startup 2026 · GITEX AI Asia Supernova semi-finalist · NVIDIA Inception · Plug and Play Cambodia</p>
      <div class="btn-row"><a class="btn" href="https://pharmkulen.com" target="_blank" rel="noopener">Visit pharmkulen.com {ICON['arrow']}</a></div>
    </div>
  </div>
</section>"""
    return layout("/ventures/", "Ventures", "MiyZapis, founded by Viacheslav Zhovtenko, and PharmKulen, founded by Khidayotullo Salakhitdinov: the companies of the Incognito Generation founders.", body, "ventures")


# ------------------------------------------------------------------ contact
def page_contact():
    form = f"""<form class="form panel" data-contact data-to="info@incognitogeneration.com" novalidate>
  <div class="two">
    <div class="field"><label for="c-name">Name</label><input id="c-name" name="name" type="text" autocomplete="name" required aria-describedby="c-name-err"><span class="err" id="c-name-err">Please tell us your name.</span></div>
    <div class="field"><label for="c-email">Email</label><input id="c-email" name="email" type="email" autocomplete="email" required aria-describedby="c-email-err"><span class="err" id="c-email-err">We need a valid email address to reply.</span></div>
  </div>
  <div class="field"><label for="c-topic">What is it about?</label><select id="c-topic" name="topic"><option>General</option><option>Press and media</option><option>Publishing and partnerships</option><option>Music licensing</option><option>Beta access</option><option>Player support</option></select></div>
  <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message" required aria-describedby="c-msg-help c-msg-err"></textarea><span class="help" id="c-msg-help">For player support, include the game, your device and what happened.</span><span class="err" id="c-msg-err">Please write a message.</span></div>
  <input class="honey" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div><button class="btn" type="submit">Send message</button></div>
  <div class="form-status" role="status" tabindex="-1"></div>
</form>"""
    rows = [("mailto:info@incognitogeneration.com", "info@incognitogeneration.com", "Email us directly"), ("/press/", "Press kit", "Fact sheet, logos, key art and screenshots"),
            ("/finalstand/support.html", "Final Stand support", "Help, privacy and account deletion"), ("/slicing-life/#help", "Slicing Life support", "Help and privacy for Slicing Life")]
    links = "".join(f'<li><a href="{h}"><span class="label" aria-hidden="true">{"@" if h.startswith("mailto") else "→"}</span><span><b>{t}</b><span class="sub">{s}</span></span>{ICON["arrow"].replace("<svg", "<svg class=arr")}</a></li>' for h, t, s in rows)
    body = f"""
<section class="hero" style="padding-bottom:clamp(72px,9vw,140px)">
  <div class="wrap split top">
    <div>
      <h1 data-load style="--d:0">Say hello.</h1>
      <p class="lede" data-load style="--d:1;margin-bottom:36px">Press, publishing, partnerships, music licensing or a question about one of our games. Write to us and a person will reply.</p>
      <ul class="index-list" data-load style="--d:2">{links}</ul>
    </div>
    <div data-load style="--d:2">{form}</div>
  </div>
</section>"""
    return layout("/contact/", "Contact", "Contact Incognito Generation: press, publishing, partnerships, music licensing and player support.", body, "contact")


# ------------------------------------------------------------------ Final Stand family
FS_PAGES = [("Overview", "/finalstand/", "index"), ("Privacy", "/finalstand/privacy.html", "privacy"), ("Terms", "/finalstand/terms.html", "terms"), ("Support", "/finalstand/support.html", "support"), ("Delete data", "/finalstand/delete-data.html", "delete-data")]


def fs_subnav(cur):
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == cur else ""}>{n}</a>' for n, h, k in FS_PAGES)
    return f'\n<nav class="subnav" data-accent="final-stand" aria-label="Final Stand"><div class="wrap"><b>Final Stand</b>{links}</div></nav>'


def legal(name):
    t = (SRC / "legal" / f"{name}.html").read_text()
    title = re.search(r"<!-- title: (.*?) -->", t).group(1)
    desc = re.search(r"<!-- desc: (.*?) -->", t).group(1)
    body = re.sub(r"<!-- (title|desc): .*? -->\n?", "", t)
    # markup only: point the extensionless links at the .html files (both URLs keep working on GitHub Pages)
    body = re.sub(r'href="/finalstand/(privacy|terms|support|delete-data)([#"])', r'href="/finalstand/\1.html\2', body)
    return title, desc, body


def page_fs_legal(name):
    title, desc, body = legal(name)
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    toc = "".join(f'<li><a href="#{i}">{re.sub(r"<[^>]+>", "", h)}</a></li>' for i, h in heads)
    toc_html = f'<aside class="toc" aria-label="On this page"><p class="label" style="margin-bottom:10px">On this page</p><ol>{toc}</ol></aside>' if heads else "<div></div>"
    page = f"""
<section class="sec" style="padding-top:calc(var(--nav-h) + 52px + clamp(32px,5vw,64px))">
  <div class="wrap doc">
    {toc_html}
    <article class="legal-body">{body}</article>
  </div>
</section>"""
    path = f"/finalstand/{name}.html"
    return layout(path, title.replace(" · Final Stand: Heart of the Grove", "") + " · Final Stand", desc, page, f"finalstand-{name}", subnav=fs_subnav(name), accent="final-stand",
                  og=og_card("final-stand", "Final Stand: Heart of the Grove key art"))


def page_fs_index():
    title, desc, body = legal("index")
    body = re.sub(r"<h1>.*?</h1>\s*", "", body)
    fs = G.GAMES["final-stand"]
    champs = "".join(f'<figure>{champ_pic(u, a)}<figcaption><b>{n}</b><span>{d}</span></figcaption></figure>'.replace("<img ", '<img style="border-radius:8px;width:100%;aspect-ratio:3/4;object-fit:cover" ', 1) for n, d, u, a in G.CHAMPIONS)
    page = f"""
<section class="bleed tall" aria-labelledby="fs-h">
  {pic(fs['hero'][0], fs['hero'][3], 1600, 740, webp=fs['hero'][1], sizes="100vw", lazy=False, high=True)}
  <div class="wrap">
    <div class="chapter-meta" data-load style="--d:0">{chip(fs['status'])}<span class="label" style="color:var(--ink-2)">iPhone, iPad, Android, macOS and Windows</span></div>
    <h1 id="fs-h" data-load style="--d:1;max-width:14ch">Final Stand: Heart of the Grove</h1>
    <p class="tag" data-load style="--d:2;font-family:var(--display);font-style:italic;font-size:clamp(1.25rem,1rem + .8vw,1.75rem);color:var(--accent);margin:14px 0 26px">{fs['tag']}</p>
    <div class="btn-row" data-load style="--d:3">{fs['buttons'].replace('<a class="btn ghost" href="/finalstand/">Support and privacy</a>', '<a class="btn ghost" href="#support">Support and privacy</a>')}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap split top">
    <div class="chapter">
      <h2 style="margin-bottom:20px">Hold the line.</h2>
      <div class="prose">{"".join(f"<p>{p}</p>" for p in fs['paras'])}</div>
      {facts(fs['facts'])}
      <p class="platforms">{fs['platforms']}</p>
    </div>
    <div><p class="label" style="margin-bottom:14px">Four of the champions</p><div class="champions">{champs}</div></div>
  </div>
</section>
<section class="sec band raised" id="support" aria-labelledby="sup-h">
  <div class="wrap narrow">
    <h2 id="sup-h">Player support and legal</h2>
    <div class="legal-body" style="margin-top:20px">{body}</div>
  </div>
</section>"""
    return layout("/finalstand/", "Final Stand: Heart of the Grove", desc, page, "finalstand", subnav=fs_subnav("index"), accent="final-stand",
                  og=og_card("final-stand", "Final Stand: Heart of the Grove key art"), ld=[ORG_REF, video_game("final-stand")])


# ------------------------------------------------------------------ Slicing Life + press
SL_SHOTS = [("/assets/screens/1_title.jpg", "Title screen: the Slicing Life logo over a pixel-art night skyline."),
            ("/assets/screens/2_play.jpg", "Level 58 in play: a cyan outline shape with hazards inside and a runner on the edge."),
            ("/assets/screens/3_clear.jpg", "Level clear card showing score, stars and the next-level button."),
            ("/assets/screens/4_chars.jpg", "Character roster: sixteen pixel-art runners, some unlocked, some priced in stars."),
            ("/assets/screens/5_levels.jpg", "Level select grid across the ten acts of the campaign."),
            ("/assets/screens/6_ranks.jpg", "Leaderboard screen with the podium and ranked players.")]
SL_OG = {"img": f"{DOMAIN}/assets/feature-1024x500.png", "w": 1024, "h": 500, "alt": "Slicing Life key art"}


def sl_subnav(cur):
    items = [("Game", "/slicing-life/", "game"), ("Trailer", "/slicing-life/#trailer", ""), ("Features", "/slicing-life/#features", ""), ("Screens", "/slicing-life/#shots", ""), ("Help", "/slicing-life/#help", ""), ("Press kit", "/press/", "press")]
    links = "".join(f'<a href="{h}"{" aria-current=page" if k and k == cur else ""}>{n}</a>' for n, h, k in items)
    return f'\n<nav class="subnav" data-accent="slicing-life" aria-label="Slicing Life"><div class="wrap"><b>Slicing Life</b>{links}</div></nav>'


def shots_rail():
    return '<div class="rail" tabindex="0" role="group" aria-label="Screenshots, scroll sideways">' + "".join(f'<div class="phone">{pic(u, a, 645, 1398, webp=shot_webp(u), sizes="230px")}</div>' for u, a in SL_SHOTS) + "</div>"


def page_slicing_life():
    body = f"""
<section class="hero" style="padding-top:calc(var(--nav-h) + 52px + clamp(40px,6vw,88px));background:radial-gradient(90% 70% at 75% 20%, oklch(0.24 0.08 230) 0%, transparent 65%)">
  <div class="wrap split">
    <div>
      <img src="/assets/icon-192.webp" alt="Slicing Life app icon" width="96" height="96" style="border-radius:22px;margin-bottom:24px" data-load fetchpriority="high">
      <h1 class="pixel-mark" data-load style="--d:1">Slicing Life</h1>
      <p class="tag" data-load style="--d:2;font-family:var(--display);font-style:italic;font-size:clamp(1.375rem,1rem + 1vw,2rem);color:var(--accent);margin:18px 0 14px">Cut the shape. Dodge the rest.</p>
      <p class="lede" data-load style="--d:3;margin-bottom:28px">Run the edge, dive across the middle, and slice off everything you do not need. Time it wrong and the hazards you were dodging take the run instead.</p>
      <div data-load style="--d:4">{store_badges("slicing-life")}<p class="platforms" style="margin-top:14px">Free to download on iOS and Android, with two optional one-time purchases.</p></div>
    </div>
    <div class="trailer-phone" id="trailer" data-trailer data-load="fade" style="--d:2;display:grid;justify-items:center">
      <div class="phone" style="--w:min(320px,72vw)"><video muted loop playsinline preload="none" poster="/assets/slicing-life/trailer-poster.jpg" width="540" height="1170" data-loop="/assets/slicing-life/trailer-loop.mp4" data-full="/assets/slicing-life/trailer-540.mp4" aria-label="Slicing Life gameplay trailer"></video></div>
      <button class="btn play-trailer" type="button">{ICON['play']} Play the trailer with sound</button>
    </div>
  </div>
</section>

<section class="sec band deep" id="features" aria-labelledby="features-h">
  <div class="wrap">
    <div class="head"><h2 id="features-h">Built as a curve, not a list</h2><p>Every level is a step up from the one before it: no filler, no spikes you cannot read.</p></div>
    <div class="feature-nums">
      <div data-reveal><span class="n">100</span><div><h3>Levels, ten acts</h3><p>Act one teaches you the field one hazard at a time. By act ten you are threading a shrinking target between ten kinds of hazard: movers, patrollers, spinning blades, magnets, shooters, pulsars, timed lasers, hunters and barriers no dive can cross.</p></div></div>
      <div data-reveal><span class="n">16</span><div><h3>Runners, sixteen powers</h3><p>Start as MASK and earn the rest. BLAZE dives quicker, PYRE burns shots off its own line, WRAITH walks through border patrols. Five elites change a run outright: AEGIS starts shielded, CRYO freezes the field, CHRONO drags it into slow motion.</p></div></div>
      <div data-reveal><span class="n">1×</span><div><h3>Daily challenge</h3><p>Every day the whole world gets the same shape, the same hazards and the same rules: Classic, MASK, one life, six cuts, no pickups. The score is checked by our server, so the daily board is the one nobody can talk their way onto.</p></div></div>
      <div data-reveal><span class="n">∞</span><div><h3>Endless</h3><p>When the campaign runs out, the waves do not. Endless picks up past level 100 and keeps climbing for as long as you can hold on, with its own leaderboard on each of the three difficulties.</p></div></div>
    </div>
  </div>
</section>

<section class="sec" id="shots" aria-labelledby="shots-h">
  <div class="wrap"><div class="head"><h2 id="shots-h">Portrait, one thumb</h2><p>No tutorials to sit through. Pick it up for a level, put it down mid-act.</p></div>{shots_rail()}</div>
</section>

<section class="sec flush" id="help" aria-labelledby="help-h">
  <div class="wrap split top">
    <div><h2 id="help-h">Help, privacy and press</h2><p class="lede" style="margin-top:16px">Player support and the privacy policy live with the game's server. Everything for press is one page and one zip.</p></div>
    <ul class="index-list">
      <li><a href="{SL_SUPPORT}" rel="noopener"><span class="label" aria-hidden="true">?</span><span><b>Player support</b><span class="sub">Help with Slicing Life</span></span>{ICON['arrow'].replace('<svg', '<svg class="arr"')}</a></li>
      <li><a href="{SL_PRIVACY}" rel="noopener"><span class="label" aria-hidden="true">§</span><span><b>Privacy policy</b><span class="sub">No personal data collected; a device id is used for leaderboards and purchases</span></span>{ICON['arrow'].replace('<svg', '<svg class="arr"')}</a></li>
      <li><a href="/press/"><span class="label" aria-hidden="true">→</span><span><b>Press kit</b><span class="sub">Fact sheet, art and screenshots</span></span>{ICON['arrow'].replace('<svg', '<svg class="arr"')}</a></li>
      <li><a href="/assets/presskit.zip" download><span class="label" aria-hidden="true">↓</span><span><b>Download presskit.zip</b><span class="sub">Icon, screenshots, key art and fact sheet</span></span>{ICON['down'].replace('<svg', '<svg class="arr"')}</a></li>
    </ul>
  </div>
</section>"""
    return layout("/slicing-life/", "Slicing Life: Cut the shape. Dodge the rest.", "Slicing Life is a pixel-art arcade slicer: 100 hand-tuned levels, 16 runners with their own powers, 10 hazards to dodge, a daily challenge and an endless mode. On iOS and Android.", body, "slicing-life",
                  subnav=sl_subnav("game"), accent="slicing-life", og=SL_OG, ld=[ORG_REF, video_game("slicing-life")])


def page_press():
    sheet = [("Title", "Slicing Life"), ("Developer", "Incognito Generation"), ("Publisher", "Incognito Generation (self-published)"),
             ("Release date", "iOS: August 2026 (v1.0). Current version 1.4.0."),
             ("Platforms", "iOS (App Store) · Android (Google Play)"),
             ("Price", "Free to download. Two one-time purchases: $0.99 remove ads, $2.99 character bundle. No subscriptions, no energy timers, no paywalled levels."),
             ("Genre", "Arcade / puzzle (area-claiming, Qix lineage)"), ("Controls", "One thumb, portrait. Drag to run the edge, drag inward to cut."),
             ("Modes", "100-level campaign across ten acts · Endless · Daily Challenge (server-scored) · Practice · three difficulties, each with its own stars and leaderboards"),
             ("Bundle ID", "<code>com.incognitogeneration.slicinglife</code>"), ("Languages", "English"),
             ("App Store", '<a href="https://apps.apple.com/app/id6805911559" rel="noopener">apps.apple.com/app/id6805911559</a>'),
             ("Google Play", '<a href="https://play.google.com/store/apps/details?id=com.incognitogeneration.slicinglife" rel="noopener">play.google.com: Slicing Life</a>'),
             ("Privacy", f'<a href="{SL_PRIVACY}" rel="noopener">Privacy policy</a>: no personal data collected; device id used for leaderboards and entitlements.')]
    dl = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in sheet)
    body = f"""
<section class="hero" style="padding-top:calc(var(--nav-h) + 52px + clamp(40px,6vw,88px))">
  <div class="wrap split">
    <div>
      <p class="label" data-load>Press kit</p>
      <h1 class="pixel-mark" data-load style="--d:1;margin-top:14px">Slicing Life</h1>
      <p class="tag" data-load style="--d:2;font-family:var(--display);font-style:italic;font-size:clamp(1.375rem,1rem + 1vw,2rem);color:var(--accent);margin:18px 0 28px">Cut the shape. Dodge the rest.</p>
      <div class="btn-row" data-load style="--d:3"><a class="btn" href="/assets/presskit.zip" download>{ICON['down']} Download presskit.zip</a><a class="btn ghost" href="https://apps.apple.com/app/id6805911559" rel="noopener">App Store</a><a class="btn ghost" href="https://play.google.com/store/apps/details?id=com.incognitogeneration.slicinglife" rel="noopener">Google Play</a></div>
    </div>
    <div class="plate r-16x9" data-load="fade" style="--d:2">{pic("/assets/feature-1024x500.png", "Slicing Life key art", 1024, 500, webp=[("/assets/feature-1024x500-1024.webp", 1024)], sizes="(max-width: 900px) 92vw, 560px", lazy=False)}</div>
  </div>
</section>
<section class="sec band deep" aria-labelledby="pitch-h">
  <div class="wrap split top">
    <h2 id="pitch-h">The pitch</h2>
    <p class="lede">Slicing Life is a pixel-art arcade slicer for one thumb. You run the edge of a shape, dive across the middle to cut a piece off, and keep going until only the target sliver is left, while ten kinds of hazard try to catch your line mid-dive. The campaign is 100 hand-tuned levels across ten acts, taught one hazard and one silhouette at a time; sixteen runners each change how a run plays rather than how it looks; a server-scored Daily Challenge gives everyone the same shape and the same six cuts once a day; and Endless picks up past level 100 for as long as you can hold on. Free to download, portrait, offline-friendly, no energy timers and no paywalled levels.</p>
  </div>
</section>
<section class="sec" aria-labelledby="why-h">
  <div class="wrap split top">
    <h2 id="why-h">Why it is different</h2>
    <ul class="index-list">
      <li><div class="row" style="grid-template-columns:1fr"><span><b>The Qix lineage, rebuilt for a thumb.</b><span class="sub">Area-claiming is a 1981 idea almost nobody ships any more; this is that loop on a phone, in portrait, with a modern difficulty curve behind it.</span></span></div></li>
      <li><div class="row" style="grid-template-columns:1fr"><span><b>Sixteen runners with real powers.</b><span class="sub">Not skins. AEGIS starts every run shielded, CRYO freezes the hazards, CHRONO drags them into slow motion, WRAITH walks straight through border patrols.</span></span></div></li>
      <li><div class="row" style="grid-template-columns:1fr"><span><b>A server-scored daily challenge.</b><span class="sub">One shared puzzle a day (Classic, MASK, one life, six cuts, no pickups), validated server-side, so the daily board is the one board nobody can talk their way onto.</span></span></div></li>
    </ul>
  </div>
</section>
<section class="sec band raised" id="facts" aria-labelledby="facts-h">
  <div class="wrap split top"><h2 id="facts-h">Fact sheet</h2><dl class="sheet">{dl}</dl></div>
</section>
<section class="sec" id="assets" aria-labelledby="assets-h">
  <div class="wrap">
    <div class="head"><h2 id="assets-h">Assets</h2><p>The zip carries the app icon at 512×512, all six iPhone screenshots at full 1290×2796, the key art, this fact sheet as <code>presskit.txt</code> and the store description as <code>description.txt</code>. Everything may be used in coverage of the game.</p></div>
    <div class="btn-row" style="margin-bottom:32px"><a class="btn" href="/assets/presskit.zip" download>{ICON['down']} Download presskit.zip</a><a class="btn ghost" href="/assets/trailer.mp4" download>Trailer (MP4, 26 s)</a></div>
    {shots_rail()}
  </div>
</section>
<section class="sec flush" id="contact" aria-labelledby="contact-h">
  <div class="wrap split top">
    <h2 id="contact-h">Contact</h2>
    <div class="prose"><p>Review codes, interviews and anything else: <a href="mailto:info@incognitogeneration.com">info@incognitogeneration.com</a>. We answer press mail the same day where we can.</p>
      <p>Video and devlogs: <a href="https://www.youtube.com/@incognitogeneration" rel="noopener">youtube.com/@incognitogeneration</a> · Player support: <a href="{SL_SUPPORT}" rel="noopener">support page</a>.</p></div>
  </div>
</section>"""
    return layout("/press/", "Slicing Life press kit", "Slicing Life press kit: fact sheet, key art, screenshots and trailer for the pixel-art arcade slicer by Incognito Generation.", body, "press",
                  subnav=sl_subnav("press"), accent="slicing-life", og=SL_OG)


# ------------------------------------------------------------------ 404 (GitHub Pages serves it for every missing path, so every URL in it is absolute)
def page_404():
    rows = [("/", "Home", "The studio, the games and the music"), ("/music/", "Music", "Four albums and twelve singles, playable right here"),
            ("/games/", "Games", "Everything that is out, in beta and in the workshop"), ("/finalstand/support.html", "Final Stand support", "Help, privacy and account deletion")]
    links = "".join(f'<li><a href="{h}" style="grid-template-columns:1fr auto"><span><b>{t}</b><span class="sub">{d}</span></span>{ICON["arrow"].replace("<svg", "<svg class=arr")}</a></li>' for h, t, d in rows)
    body = f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <p class="label" data-load>Error 404</p>
      <h1 data-load style="--d:1;margin-top:12px">This page is off the record.</h1>
      <p class="lede" data-load style="--d:2;margin:20px 0 32px">The link may be old, or the page moved when the studio site was rebuilt. Everything is still here, and the music keeps playing.</p>
      <ul class="index-list" data-load style="--d:3">{links}</ul>
    </div>
    <div data-load="fade" style="--d:2;display:grid;place-items:center">{record("emblem", "min(360px, 72vw)")}</div>
  </div>
</section>"""
    return layout("/404.html", "Page not found", "This page could not be found on incognitogeneration.com.", body, "notfound", index=False)


def sitemap():
    urls = []
    for f in PAGES:
        if f == "404.html":
            continue
        urls.append(DOMAIN + "/" + (f[:-len("index.html")] if f.endswith("index.html") else f))
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"


# ------------------------------------------------------------------ build
PAGES = {"index.html": page_home, "games/index.html": page_games, "music/index.html": page_music, "films/index.html": page_films, "about/index.html": page_about,
         "ventures/index.html": page_ventures, "contact/index.html": page_contact,
         "slicing-life/index.html": page_slicing_life, "press/index.html": page_press,
         "finalstand/index.html": page_fs_index, "404.html": page_404}
for _n in ["privacy", "terms", "support", "delete-data"]:
    PAGES[f"finalstand/{_n}.html"] = (lambda n: lambda: page_fs_legal(n))(_n)

if __name__ == "__main__":
    import arena
    PAGES["arena/index.html"] = lambda: layout("/arena/", "Elemental Arena", arena.DESC, arena.body(ICON, pic, chip, facts, browser), "arena", accent="elemental-arena",
                                                 og=og_card("elemental-arena", "Elemental Arena: elemental creatures"), ld=[ORG_REF, video_game("elemental-arena")])
    for f, fn in PAGES.items():
        out = fn()
        assert "—" not in re.sub(r"<!--.*?-->", "", out), f"em dash in {f}"
        p = ROOT / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(out)
        print("wrote", f)
    (ROOT / "sitemap.xml").write_text(sitemap())
    print("wrote sitemap.xml")
