#!/usr/bin/env python3
"""Builds the Crown Shisha Catering site into _site/.

No dependencies beyond Python 3.10+. Pages live in src/pages as HTML
fragments that start with a JSON front matter comment:

    <!--page {"title": "...", "description": "...", "path": "/faq/"} -->

Placeholders such as {{phone}} or {{flavour_grid}} are filled in here,
and every page gets the shared header, footer, meta tags, JSON-LD, the
sitemap, llms.txt and llms-full.txt.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "_site"
SITE = json.loads((SRC / "site.json").read_text())
FLAV = json.loads((SRC / "flavours.json").read_text())
CONTENT = json.loads((SRC / "content.json").read_text())
TODAY = dt.date.today().isoformat()
BASE = SITE["url"].rstrip("/")
e = html.escape


def abs_url(path: str) -> str:
    return BASE + path


# ------------------------------------------------------------------ icons
ICONS = {
    "crown": '<path d="M3 18h18M4 18 3 7l5 4 4-7 4 7 5-4-1 11"/>',
    "check": '<path d="M5 12.5 10 17l9-10"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12Z"/><circle cx="12" cy="9" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1M10 21v-3h4v3"/>',
    "heart": '<path d="M12 20s-8-4.7-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6.3-8 11-8 11Z"/>',
    "cake": '<path d="M4 21h16v-8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8ZM4 15c2 1.5 4 1.5 6 0s4-1.5 6 0 3 1 4 .5M12 11V8M12 5.5c.8-.8.8-1.7 0-2.5-.8.8-.8 1.7 0 2.5Z"/>',
    "sparkles": '<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8L12 3ZM19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9L12 3Z"/>',
    "chat": '<path d="M4 19.5 5.5 15A8 8 0 1 1 9 18.5L4 19.5Z"/><path d="M9 10.5h.01M12 10.5h.01M15 10.5h.01"/>',
    "flame": '<path d="M12 21a6 6 0 0 0 6-6c0-4-3-6-4-10-2 2-2.5 4-2.5 5.5C10 9.5 9 8 9 6.5 7 8.5 6 11 6 15a6 6 0 0 0 6 6Z"/>',
    "leaf": '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19c3-4 6-6.5 10-8.5"/>',
    "gem": '<path d="M6 3h12l3 6-9 12L3 9l3-6ZM3 9h18M9 3l3 18M15 3l-3 18"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1Z"/><circle cx="12" cy="13.5" r="3.5"/>',
    "truck": '<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    "glass": '<path d="M7 3h10l-1 8a4 4 0 0 1-8 0L7 3ZM12 15v6M8.5 21h7"/>',
    "home": '<path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-6h4v6"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 7 5-3 5 3-1.5-7"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
    "whatsapp": '<path d="M4 20l1.3-4A8.5 8.5 0 1 1 8.4 19L4 20Z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 1a4 4 0 0 1-2.4-2.4l1-1-1-2L9 8.5Z"/>',
    "wind": '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h8"/>',
    "pause": '<path d="M9 5v14M15 5v14"/>',
    "play": '<path d="M7 4.5v15l12-7.5-12-7.5Z"/>',
    "cap": '<path d="M2 9l10-5 10 5-10 5L2 9Z"/><path d="M6 11v5c3 2 9 2 12 0v-5M22 9v6"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" aria-hidden="true" viewBox="0 0 24 24">{ICONS[name]}</svg>'


BRAND_MARK = (
    '<svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true">'
    '<defs><linearGradient id="bm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1dcaa"/>'
    '<stop offset=".55" stop-color="#d4b06a"/><stop offset="1" stop-color="#9c7630"/></linearGradient></defs>'
    '<circle cx="32" cy="32" r="30" fill="none" stroke="url(#bm)" stroke-width="2"/>'
    '<path d="M16 42h32l2.5-20-9.5 7.5L32 16l-9 13.5L13.5 22 16 42Z" fill="url(#bm)"/>'
    '<rect x="16" y="45" width="32" height="3.5" rx="1.75" fill="url(#bm)"/>'
    '<circle cx="32" cy="14" r="2.6" fill="url(#bm)"/><circle cx="12.5" cy="20.5" r="2.2" fill="url(#bm)"/>'
    '<circle cx="51.5" cy="20.5" r="2.2" fill="url(#bm)"/></svg>'
)

HOOKAH_ART = """<svg class="hookah" viewBox="0 0 300 420" role="img" aria-label="Illustration of an ornate gold shisha">
<defs>
<linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="#8a6526"/><stop offset=".45" stop-color="#f1dcaa"/><stop offset="1" stop-color="#9c7630"/></linearGradient>
<radialGradient id="vase" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#3a2a14" stop-opacity=".2"/><stop offset=".6" stop-color="#d4b06a" stop-opacity=".28"/><stop offset="1" stop-color="#d4b06a" stop-opacity=".55"/></radialGradient>
</defs>
<g class="smoke"><path d="M150 40c-12-14 12-22 0-36"/><path d="M140 44c-14-16 10-26-2-42"/><path d="M160 44c12-16-10-26 2-42"/></g>
<path d="M128 58h44l-6 22h-32z" fill="url(#hg)"/>
<rect x="120" y="50" width="60" height="10" rx="5" fill="url(#hg)"/>
<rect x="143" y="80" width="14" height="150" fill="url(#hg)"/>
<ellipse cx="150" cy="108" rx="30" ry="7" fill="url(#hg)"/>
<path d="M135 150c0-10 30-10 30 0l-4 30h-22z" fill="url(#hg)" opacity=".9"/>
<ellipse cx="150" cy="200" rx="22" ry="6" fill="url(#hg)"/>
<path d="M157 170c40 0 70 20 82 60 6 22 4 52-8 72" fill="none" stroke="url(#hg)" stroke-width="6" stroke-linecap="round"/>
<path d="M228 300c-6 14-2 26 10 30" fill="none" stroke="url(#hg)" stroke-width="8" stroke-linecap="round"/>
<path d="M110 236h80c6 0 8 6 6 12-4 10-8 14-8 24 0 18 34 30 34 72 0 40-34 66-72 66s-72-26-72-66c0-42 34-54 34-72 0-10-4-14-8-24-2-6 0-12 6-12z" fill="url(#vase)" stroke="url(#hg)" stroke-width="3"/>
<path d="M88 330c20 10 104 10 124 0" fill="none" stroke="url(#hg)" stroke-width="2" opacity=".7"/>
<path d="M96 360c18 9 90 9 108 0" fill="none" stroke="url(#hg)" stroke-width="1.5" opacity=".5"/>
<circle cx="120" cy="300" r="5" fill="#f1dcaa" opacity=".35"/><circle cx="175" cy="320" r="3" fill="#f1dcaa" opacity=".3"/><circle cx="140" cy="350" r="4" fill="#f1dcaa" opacity=".25"/>
</svg>"""

ORB_COLOURS = {
    "double-apple-reserve": ("#f7c1a0", "#a8321f"), "purple-majesty-grape": ("#c9a3f0", "#4b2272"),
    "summer-harvest-watermelon": ("#ffb3b8", "#c73b50"), "lemon-zest-mint": ("#fff2a6", "#7ab55c"),
    "citrus-symphony": ("#ffd08a", "#d0661c"), "tropical-kiwi": ("#d7f59a", "#4f8a2b"),
    "premium-gum-mint": ("#ffd1ec", "#4fb7a3"), "pure-spearmint-reserve": ("#c8f7e1", "#2c8c68"),
    "lime-eucalyptus": ("#e4ffb0", "#3e7d5a"), "luxury-rose-66": ("#ffd3df", "#b03a64"),
    "signature-lady-killer": ("#fff0d0", "#8f6bb5"), "traditional-pan": ("#e7f5c0", "#6b5a2a"),
}

# ------------------------------------------------------------------ components
FLAVOURS = {f["slug"]: f for f in FLAV["flavours"]}
COLLECTIONS = {c["id"]: c for c in FLAV["collections"]}


def stats_html() -> str:
    items = "".join(f'<div class="stat"><b data-count>{e(s["value"])}</b><span>{e(s["label"])}</span></div>' for s in SITE["stats"])
    return f'<div class="stats reveal">{items}</div>'


def video(name: str, cls: str = "", eager: bool = False) -> str:
    """A muted, looping background video. It plays only while on screen
    (see site.js), and shows its poster image to visitors who prefer
    reduced motion or are saving data."""
    src = f"/assets/media/{name}"
    return (
        f'<div class="media {cls}"><video class="media-video" muted loop playsinline disablepictureinpicture '
        f'preload="{"auto" if eager else "none"}" poster="{src}.webp" aria-hidden="true" tabindex="-1" data-play{" data-eager" if eager else ""}>'
        f'<source src="{src}.av1.mp4" type=\'video/mp4; codecs="av01.0.05M.08"\'><source src="{src}.mp4" type="video/mp4"></video></div>'
    )


def video_toggle() -> str:
    return (f'<button type="button" class="icon-btn video-toggle" aria-label="Pause background video" aria-pressed="false">'
            f'{icon("pause", "icon i-pause")}{icon("play", "icon i-play")}</button>')


REEL = [
    ("attendants-how-it-works", "Coals prepared with care", "Natural coals heated properly and handled safely by your attendant."),
    ("flavour-menu", "Bowls packed by hand", "Every bowl is packed fresh with your chosen flavours."),
    ("attendant-deliver", "Served to your guests", "Fresh shishas brought out and swapped all event long."),
]


def reel() -> str:
    tiles = "".join(f'<figure class="reel-tile reveal">{video(n, "media-tall")}<figcaption><b>{e(t)}</b><span>{e(d)}</span></figcaption></figure>' for n, t, d in REEL)
    return f'<div class="reel">{tiles}</div>'


def service_cards(link_base: str = "/services/") -> str:
    out = []
    for s in CONTENT["services"]:
        pts = "".join(f"<li>{icon('check')}{e(p)}</li>" for p in s["points"])
        out.append(
            f'<article class="card card-link card-has-media reveal">{video(s["media"], "card-media")}<div class="card-icon">{icon(s["icon"])}</div>'
            f'<span class="kicker">{e(s["kicker"])}</span>'
            f'<h3><a class="stretched" href="{link_base}{s["slug"]}/">{e(s["short"])}</a></h3>'
            f'<p class="muted">{e(s["summary"])}</p><ul class="checks">{pts}</ul>'
            f'<span class="more">Explore {e(s["short"].lower())} {icon("arrow")}</span></article>'
        )
    return f'<div class="grid grid-2">{"".join(out)}</div>'


def flavour_card(f: dict) -> str:
    c1, c2 = ORB_COLOURS.get(f["slug"], ("#f4d58d", "#a8742a"))
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in f["tags"])
    pairs = ", ".join(f'<a href="/flavours/#{p}">{e(FLAVOURS[p]["name"])}</a>' for p in f["pairs"] if p in FLAVOURS)
    search = " ".join([f["name"], f["description"], *f["tags"], COLLECTIONS[f["collection"]]["name"]]).lower()

    def meter(lbl: str, v: int) -> str:
        return f'<div class="meter"><span>{lbl}</span><i style="--v:{v}" role="img" aria-label="{lbl} {v} out of 5"></i></div>'

    return (
        f'<article class="flavour" id="{f["slug"]}" data-collection="{f["collection"]}" data-search="{e(search)}">'
        f'<div class="flavour-top"><div class="flavour-orb" style="--c1:{c1};--c2:{c2}" aria-hidden="true"></div>'
        f'<span class="badge">{e(f["badge"])}</span></div>'
        f'<h3>{e(f["name"])}</h3>'
        f'<div class="tags">{tags}<span class="tag">{e(COLLECTIONS[f["collection"]]["name"])}</span></div>'
        f'<p>{e(f["description"])}</p>'
        f'<div class="meters">{meter("Intensity", f["intensity"])}{meter("Sweetness", f["sweetness"])}{meter("Cooling", f["cooling"])}</div>'
        f'<p class="pairs">Pairs well with {pairs}</p>'
        f'<button type="button" class="btn btn-ghost btn-sm pick" data-slug="{f["slug"]}" aria-pressed="false">Add to my mix</button>'
        "</article>"
    )


def flavour_grid() -> str:
    chips = '<button type="button" class="chip" data-filter="all" aria-pressed="true">All flavours</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{c["id"]}" aria-pressed="false">{e(c["name"])}</button>' for c in FLAV["collections"])
    cards = "".join(flavour_card(f) for f in FLAV["flavours"])
    return (
        f'<div class="flavour-tools"><div class="chips" role="group" aria-label="Filter by collection">{chips}</div>'
        f'<label class="search"><span class="sr-only">Search flavours</span>{icon("search")}'
        f'<input id="flavour-search" type="search" placeholder="Search flavours, e.g. mint, rose, tropical" autocomplete="off"></label></div>'
        f'<p class="muted" aria-live="polite" id="flavour-count">{len(FLAV["flavours"])} flavours</p>'
        f'<div class="flavour-grid" id="flavour-grid">{cards}</div>'
        f'<div class="empty-state" id="flavour-empty" hidden>No flavours match that search. Try another word, or <a href="/contact/">ask us for a custom blend</a>.</div>'
        '<div class="mix-tray" role="region" aria-label="Your flavour mix"><strong>Your mix 0/3</strong><div class="mix-list"></div>'
        '<button type="button" class="btn btn-ghost btn-sm mix-clear">Clear</button>'
        '<a class="btn btn-gold btn-sm" href="/contact/">Book with this mix</a></div>'
    )


def flavour_highlights() -> str:
    picks = ["double-apple-reserve", "premium-gum-mint", "signature-lady-killer", "luxury-rose-66"]
    return f'<div class="flavour-grid">{"".join(flavour_card(FLAVOURS[p]) for p in picks)}</div>'


def package_cards() -> str:
    out = []
    for p in CONTENT["packages"]:
        feats = "".join(f"<li>{icon('check')}{e(x)}</li>" for x in p["features"])
        rib = '<span class="ribbon">Most popular</span>' if p.get("featured") else ""
        btn = "btn-gold" if p.get("featured") else "btn-ghost"
        out.append(
            f'<article class="package reveal{" featured" if p.get("featured") else ""}" id="{p["id"]}">{rib}'
            f'<h3>{e(p["name"])}</h3><p class="for">{e(p["for"])}</p>'
            f'<div class="big"><div><b>{p["shishas"]}</b><span>Shishas</span></div><div><b>{e(p["hours"])}</b><span>{e(p["hours_label"])}</span></div></div>'
            f'<ul class="checks">{feats}</ul>'
            f'<a class="btn {btn} btn-block" href="/contact/?package={p["id"]}">Get a quote for {e(p["name"])}</a></article>'
        )
    return f'<div class="packages">{"".join(out)}</div>'


def compare_table() -> str:
    head = '<tr><th scope="col">Feature</th><th scope="col">Essential</th><th scope="col" class="hl">Premium</th><th scope="col">Executive</th></tr>'
    rows = []
    for r in CONTENT["compare"]:
        cells = []
        for i, v in enumerate(r[1:]):
            hl = ' class="hl"' if i == 1 else ""
            if v == "yes":
                cells.append(f'<td{hl}><span class="yes">{icon("check")}<span class="sr-only">Included</span></span></td>')
            elif v == "no":
                cells.append(f'<td{hl}><span class="no" aria-label="Not included">–</span></td>')
            else:
                cells.append(f"<td{hl}>{e(v)}</td>")
        rows.append(f'<tr><th scope="row">{e(r[0])}</th>{"".join(cells)}</tr>')
    return f'<div class="table-scroll reveal"><table class="compare"><caption>Compare what each package includes.</caption><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


def planner() -> str:
    return (
        '<div class="planner panel reveal" id="planner">'
        '<div><h3>Find your package</h3><p class="muted">Move the sliders to match your event. You\'ll get a recommendation you can send straight to us.</p>'
        '<div class="range-row"><label for="pl-guests">Guests <output id="pl-guests-out" for="pl-guests">60</output></label>'
        '<input type="range" id="pl-guests" min="10" max="250" step="5" value="60"></div>'
        '<div class="range-row"><label for="pl-hours">Hours of service <output id="pl-hours-out" for="pl-hours">5 h</output></label>'
        '<input type="range" id="pl-hours" min="2" max="10" step="1" value="5"></div></div>'
        '<div class="planner-result"><span class="eyebrow">We recommend</span><div class="rec" id="pl-rec" aria-live="polite">Premium</div>'
        '<p class="why" id="pl-why">15 shishas and two attendants over 6 hours keep a celebration of this size flowing.</p>'
        f'<a class="btn btn-gold" id="pl-link" href="/contact/?package=premium">Get a quote {icon("arrow")}</a>'
        '<p class="hint">A guide only. Every package can be customised.</p></div></div>'
    )


def reviews_html() -> str:
    stars = "".join(icon("star") for _ in range(5))
    out = []
    for r in CONTENT["reviews"]:
        out.append(
            f'<figure class="card review reveal"><div class="stars" role="img" aria-label="5 out of 5 stars">{stars}</div>'
            f'<blockquote>“{e(r["quote"])}”</blockquote>'
            f'<figcaption><b>{e(r["name"])}</b><span>{e(r["role"])}</span></figcaption></figure>'
        )
    return f'<div class="grid grid-3">{"".join(out)}</div>'


def faq_group(name: str | None = None, limit: int | None = None, items: list | None = None) -> str:
    groups = CONTENT["faq"] if name is None else [g for g in CONTENT["faq"] if g["group"] == name]
    out = []
    for g in groups:
        qs = items if items is not None else g["items"][:limit] if limit else g["items"]
        det = "".join(f'<details><summary>{e(i["q"])}</summary><div class="answer"><p>{linkify(i["a"])}</p></div></details>' for i in qs)
        title = f'<h2 class="h3">{e(g["group"])}</h2>' if name is None else ""
        out.append(f'<div class="faq-group">{title}<div class="faq">{det}</div></div>')
        if items is not None:
            break
    return "".join(out)


def pick_faq(*questions_starting: str) -> list:
    allq = [i for g in CONTENT["faq"] for i in g["items"]]
    return [next(i for i in allq if i["q"].startswith(s)) for s in questions_starting]


def faq_mini(*starts: str) -> str:
    det = "".join(f'<details><summary>{e(i["q"])}</summary><div class="answer"><p>{linkify(i["a"])}</p></div></details>' for i in pick_faq(*starts))
    return f'<div class="faq">{det}</div>'


def linkify(text: str) -> str:
    t = e(text)
    t = t.replace(SITE["phone_display"], f'<a href="tel:{SITE["phone_e164"]}">{SITE["phone_display"]}</a>')
    t = t.replace(SITE["email_public"], f'<a href="mailto:{SITE["email_public"]}">{SITE["email_public"]}</a>')
    return t


def areas_html() -> str:
    out = "".join(f'<div class="area reveal"><h3>{icon("pin")}{e(a["name"])}</h3><p>{e(a["note"])}</p></div>' for a in SITE["areas"])
    return f'<div class="areas">{out}</div>'


def cta(title: str = "Ready to plan your shisha lounge?", text: str = "Tell us about your event and we'll send a tailored quote, usually the same day.") -> str:
    return (
        f'<section class="section"><div class="wrap"><div class="cta-band reveal"><img class="cta-bg" src="/assets/media/custom-events-cta.webp" alt="" loading="lazy" decoding="async"><div><h2>{e(title)}</h2><p>{e(text)}</p></div>'
        f'<div class="actions"><a class="btn btn-gold btn-lg" href="/contact/">Get a free quote {icon("arrow")}</a>'
        f'<a class="btn btn-ghost btn-lg" href="tel:{SITE["phone_e164"]}">{icon("phone")} Call {SITE["phone_display"]}</a></div></div></div></section>'
    )


# ------------------------------------------------------------------ schema
ORG_ID = BASE + "/#business"


def schema_business() -> dict:
    return {
        "@type": ["LocalBusiness", "FoodService"],
        "@id": ORG_ID,
        "name": SITE["name"],
        "alternateName": [SITE["short_name"], "Crown Shisha Toronto"],
        "description": SITE["description"],
        "url": BASE + "/",
        "logo": abs_url("/assets/img/logo-512.png"),
        "image": [abs_url("/assets/img/og-default.png")],
        "telephone": SITE["phone_e164"],
        "email": SITE["email_public"],
        "currenciesAccepted": "CAD",
        "address": {"@type": "PostalAddress", "addressLocality": "Toronto", "addressRegion": "ON", "addressCountry": "CA"},
        "areaServed": [{"@type": "City", "name": a["name"].split(" and ")[0], "containedInPlace": {"@type": "AdministrativeArea", "name": "Ontario"}} for a in SITE["areas"]]
        + [{"@type": "AdministrativeArea", "name": "Greater Toronto Area"}],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "09:00", "closes": "23:00"}],
        "contactPoint": [{"@type": "ContactPoint", "contactType": "reservations", "telephone": SITE["phone_e164"], "email": SITE["email_public"], "areaServed": "CA-ON", "availableLanguage": ["English"]}],
        "knowsAbout": ["Shisha catering", "Hookah catering", "Event catering", "Wedding shisha lounge", "Corporate event entertainment", "Shisha flavours"],
        "slogan": SITE["tagline"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Shisha catering packages",
            "itemListElement": [
                {"@type": "Offer", "name": f'{p["name"]} package', "description": "; ".join(p["features"]), "url": abs_url(f'/packages/#{p["id"]}'),
                 "itemOffered": {"@type": "Service", "name": f'{p["name"]} shisha catering package', "serviceType": "Shisha catering"}}
                for p in CONTENT["packages"]
            ],
        },
        "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": abs_url("/contact/"), "actionPlatform": ["http://schema.org/DesktopWebPlatform", "http://schema.org/MobileWebPlatform"]}, "name": "Request a shisha catering quote"},
    }


def schema_website() -> dict:
    return {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": SITE["name"], "inLanguage": "en-CA", "publisher": {"@id": ORG_ID}}


def schema_breadcrumbs(crumbs: list[tuple[str, str]]) -> dict:
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(p)} for i, (n, p) in enumerate(crumbs)]}


def schema_faq(items: list) -> dict:
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": i["a"]}} for i in items]}


def schema_service(s: dict, path: str) -> dict:
    return {
        "@type": "Service", "@id": abs_url(path) + "#service", "name": s["name"], "serviceType": "Shisha catering", "description": s["summary"],
        "provider": {"@id": ORG_ID}, "areaServed": {"@type": "AdministrativeArea", "name": "Greater Toronto Area"}, "url": abs_url(path),
        "audience": {"@type": "PeopleAudience", "suggestedMinAge": SITE["legal_age"]},
        "offers": {"@type": "Offer", "url": abs_url("/contact/"), "availability": "https://schema.org/InStock", "priceCurrency": "CAD", "description": "Quoted per event"},
    }


def schema_menu() -> dict:
    return {
        "@type": "Menu", "@id": abs_url("/flavours/") + "#menu", "name": "Crown Shisha flavour menu", "inLanguage": "en-CA",
        "hasMenuSection": [
            {"@type": "MenuSection", "name": c["name"], "description": c["blurb"],
             "hasMenuItem": [{"@type": "MenuItem", "name": f["name"], "description": f["description"], "url": abs_url(f'/flavours/#{f["slug"]}')} for f in FLAV["flavours"] if f["collection"] == c["id"]]}
            for c in FLAV["collections"]
        ],
    }


# ------------------------------------------------------------------ layout
def head(meta: dict, path: str) -> str:
    title = meta["title"]
    full_title = title if SITE["short_name"] in title else f'{title} | {SITE["short_name"]}'
    desc = meta["description"]
    url = abs_url(path)
    og = abs_url(meta.get("og", "/assets/img/og-default.png"))
    robots = "noindex, follow" if meta.get("noindex") else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
    kw = meta.get("keywords", "shisha catering Toronto, hookah catering GTA, shisha catering for weddings, corporate shisha catering, hookah rental Toronto, shisha party service")
    return f"""<!DOCTYPE html>
<html lang="en-CA" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="keywords" content="{e(kw)}">
<meta name="robots" content="{robots}">
<meta name="author" content="{e(SITE['name'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en-CA" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#100d0a">
<meta name="color-scheme" content="dark light">
<meta name="format-detection" content="telephone=yes">
<meta name="geo.region" content="CA-ON">
<meta name="geo.placename" content="Toronto">
<meta name="geo.position" content="43.6532;-79.3832">
<meta name="ICBM" content="43.6532, -79.3832">
<meta property="og:type" content="{meta.get('og_type', 'website')}">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:locale" content="en_CA">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(SITE['name'])}: premium shisha catering in Toronto and the GTA">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(full_title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Manrope:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V}">
{f'<link rel="preload" as="image" href="/assets/media/{meta["video"]}.webp" fetchpriority="high">' if meta.get("video") else ""}
<script>try{{var t=localStorage.getItem("crown-theme");t=t?JSON.parse(t):(matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<script type="application/ld+json">{json.dumps(meta["_schema"], ensure_ascii=False, separators=(",", ":"))}</script>
</head>"""


def header(path: str) -> str:
    links = []
    for n in SITE["nav"]:
        cur = ' aria-current="page"' if path == n["href"] or (n["href"] != "/" and path.startswith(n["href"])) else ""
        links.append(f'<li><a href="{n["href"]}"{cur}>{e(n["label"])}</a></li>')
    links.append(f'<li class="nav-cta-mobile"><a href="/contact/"{" aria-current=\"page\"" if path == "/contact/" else ""}>Book now</a></li>')
    return f"""<body>
<a class="skip-link" href="#main">Skip to content</a>
<div class="agebar"><strong>{SITE['legal_age']}+</strong> Shisha service is for guests aged {SITE['legal_age']} and older. Please enjoy responsibly.</div>
<header class="header">
<div class="wrap header-inner">
<a class="brand" href="/" aria-label="{e(SITE['name'])}, home">{BRAND_MARK}<span class="brand-name"><b>Crown Shisha</b><small>Catering</small></span></a>
<nav class="nav" id="site-nav" aria-label="Main"><ul>{''.join(links)}</ul></nav>
<div class="header-actions">
<button type="button" class="icon-btn theme-toggle" aria-label="Switch theme">{icon('sun', 'icon sun')}{icon('moon', 'icon moon')}</button>
<a class="btn btn-gold btn-sm" href="/contact/">Get a quote</a>
<button type="button" class="icon-btn menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="site-nav">{icon('menu')}</button>
</div>
</div>
</header>
<main id="main">"""


def footer() -> str:
    svc = "".join(f'<li><a href="/services/{s["slug"]}/">{e(s["short"])}</a></li>' for s in CONTENT["services"])
    return f"""</main>
<footer class="footer">
<div class="wrap">
<div class="footer-grid">
<div>
<a class="brand" href="/" aria-label="{e(SITE['name'])}, home">{BRAND_MARK}<span class="brand-name"><b>Crown Shisha</b><small>Catering</small></span></a>
<p style="margin-top:1.2rem">{e(SITE['description'])}</p>
</div>
<div><h2>Services</h2><ul>{svc}<li><a href="/packages/">Packages</a></li><li><a href="/flavours/">Flavour menu</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/about/">About us</a></li><li><a href="/how-it-works/">How it works</a></li><li><a href="/reviews/">Reviews</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/service-areas/">Service areas</a></li><li><a href="/contact/">Contact and booking</a></li></ul></div>
<div><h2>Get in touch</h2><ul>
<li><a href="tel:{SITE['phone_e164']}">{SITE['phone_display']}</a></li>
<li><a href="mailto:{SITE['email_public']}">{SITE['email_public']}</a></li>
<li><span class="muted">{e(SITE['hours_display'])}</span></li>
<li><span class="muted">{e(SITE['region'])}</span></li>
</ul></div>
</div>
<div class="footer-bottom">
<span>&copy; <span data-year>{dt.date.today().year}</span> {e(SITE['name'])}. All rights reserved. Service for guests {SITE['legal_age']}+ only.</span>
<span><a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/sitemap.xml">Sitemap</a> · Made by TYF Sadik</span>
</div>
</div>
</footer>
<div class="mobile-bar"><a class="btn btn-ghost" href="tel:{SITE['phone_e164']}">{icon('phone')} Call</a><a class="btn btn-gold" href="/contact/">Get a quote</a></div>
<button type="button" class="icon-btn to-top" aria-label="Back to top">{icon('arrow-up')}</button>
<script>window.CROWN={json.dumps({"emailBooking": SITE["email_booking"], "phoneDigits": SITE["phone_e164"].lstrip("+"), "flavours": {f["slug"]: f["name"] for f in FLAV["flavours"]}}, separators=(",", ":"))};</script>
<script src="/assets/js/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def crumbs_html(crumbs: list[tuple[str, str]]) -> str:
    items = []
    for i, (n, p) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append(f'<li aria-current="page">{e(n)}</li>')
        else:
            items.append(f'<li><a href="{p}">{e(n)}</a></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'


# ------------------------------------------------------------------ build
ASSET_V = "2"
# Set SITE_BASE=/crown-shisha to preview the site under a sub-path (it is then hidden from search engines).
import os
BASE_PATH = os.environ.get("SITE_BASE", "").rstrip("/")
PLACEHOLDERS = {
    "stats": stats_html, "service_cards": service_cards, "flavour_grid": flavour_grid, "flavour_highlights": flavour_highlights,
    "packages": package_cards, "compare": compare_table, "planner": planner, "reviews": reviews_html, "areas": areas_html,
    "faq_all": lambda: faq_group(None), "cta": cta, "hookah_art": lambda: HOOKAH_ART, "reel": reel, "video_toggle": video_toggle, "hero_video": lambda: video("hero", "hero-media", eager=True) + video_toggle(),
}


def render_fragment(body: str) -> str:
    def repl(m: re.Match) -> str:
        key = m.group(1)
        if key.startswith("icon:"):
            return icon(key[5:])
        if key.startswith("video:"):
            n, _, cls = key[6:].partition("|")
            return video(n.strip(), cls.strip())
        if key.startswith("faq:"):
            return faq_mini(*[s.strip() for s in key[4:].split("|")])
        if key.startswith("cta:"):
            t, _, x = key[4:].partition("|")
            return cta(t.strip(), x.strip()) if x else cta(t.strip())
        if key in PLACEHOLDERS:
            return PLACEHOLDERS[key]()
        simple = {
            "name": SITE["name"], "phone": SITE["phone_display"], "tel": SITE["phone_e164"], "email": SITE["email_public"],
            "hours": SITE["hours_display"], "age": str(SITE["legal_age"]), "flavour_count": str(len(FLAV["flavours"])),
            "whatsapp": "https://wa.me/" + SITE["phone_e164"].lstrip("+"),
        }
        if key in simple:
            return e(simple[key])
        raise KeyError(f"unknown placeholder {{{{{key}}}}}")
    return re.sub(r"\{\{([^}]+)\}\}", repl, body)


def parse_page(p: Path) -> tuple[dict, str]:
    txt = p.read_text()
    m = re.match(r"\s*<!--page\s+(\{.*?\})\s*-->", txt, re.S)
    if not m:
        raise SystemExit(f"{p}: missing <!--page {{...}} --> header")
    return json.loads(m.group(1)), txt[m.end():]


def page_schema(meta: dict, path: str, body_html: str) -> dict:
    graph = [schema_website(), schema_business()]
    crumbs = meta.get("_crumbs")
    if crumbs and len(crumbs) > 1:
        graph.append(schema_breadcrumbs(crumbs))
    graph.append({
        "@type": meta.get("schema_type", "WebPage"), "@id": abs_url(path) + "#webpage", "url": abs_url(path), "name": meta["title"],
        "description": meta["description"], "isPartOf": {"@id": BASE + "/#website"}, "about": {"@id": ORG_ID}, "inLanguage": "en-CA",
        "dateModified": TODAY, "primaryImageOfPage": {"@type": "ImageObject", "url": abs_url(f'/assets/media/{meta["video"]}.webp' if meta.get("video") else meta.get("og", "/assets/img/og-default.png"))},
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", ".lead"]},
    })
    for extra in meta.get("schema", []):
        if extra == "faq_all":
            graph.append(schema_faq([i for g in CONTENT["faq"] for i in g["items"]]))
        elif extra.startswith("faq:"):
            graph.append(schema_faq(pick_faq(*[s.strip() for s in extra[4:].split("|")])))
        elif extra == "menu":
            graph.append(schema_menu())
        elif extra.startswith("service:"):
            s = next(x for x in CONTENT["services"] if x["slug"] == extra[8:])
            graph.append(schema_service(s, path))
    return {"@context": "https://schema.org", "@graph": graph}


def build() -> list[dict]:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for f in (ROOT / "static").iterdir():
        if f.is_dir():
            shutil.copytree(f, OUT / f.name)
        else:
            shutil.copy2(f, OUT / f.name)

    pages = []
    for p in sorted((SRC / "pages").rglob("*.html")):
        meta, body = parse_page(p)
        path = meta["path"]
        crumbs = [("Home", "/")] + [tuple(c) for c in meta.get("crumbs", [])]
        meta["_crumbs"] = crumbs
        hero = ""
        if meta.get("hero", True) and path != "/":
            vid = meta.get("video")
            hero = (
                f'<section class="page-hero{" page-hero-video" if vid else ""}">'
                + (video(vid, "hero-media", eager=True) + video_toggle() if vid else "")
                + f'<div class="wrap">{crumbs_html(crumbs) if len(crumbs) > 1 else ""}'
                f'<span class="eyebrow">{e(meta.get("eyebrow", SITE["short_name"]))}</span>'
                f'<h1>{meta.get("h1", e(meta["title"]))}</h1>'
                f'{("<p class=\"lead\">" + meta["lead"] + "</p>") if meta.get("lead") else ""}'
                f'{meta.get("hero_extra", "")}</div></section>'
            )
        body_html = render_fragment(hero + body)
        meta["_schema"] = page_schema(meta, path, body_html)
        doc = head(meta, path) + header(path) + body_html + footer()
        if BASE_PATH:
            doc = re.sub(r'(href|src|action|content|poster)="/(?!/)', rf'\1="{BASE_PATH}/', doc)
            doc = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', doc).replace(
                "window.CROWN={", 'window.CROWN={"base":"' + BASE_PATH + '",')
        dest = OUT / ("404.html" if path == "/404.html" else path.strip("/") + "/index.html" if path != "/" else "index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(doc)
        pages.append({"path": path, "title": meta["title"], "description": meta["description"], "priority": meta.get("priority", 0.7),
                      "changefreq": meta.get("changefreq", "monthly"), "noindex": meta.get("noindex", False), "text": text_of(body_html)})

    write_sitemap(pages)
    write_llms(pages)
    (OUT / "CNAME").write_text("crownshisha.ca\n")
    (OUT / ".nojekyll").write_text("")
    return pages


def text_of(h: str) -> str:
    h = re.sub(r"<(script|style|svg|button|nav)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"<(h[1-4])[^>]*>", lambda m: "\n\n" + "#" * (int(m.group(1)[1]) + 1) + " ", h)
    h = re.sub(r"</(p|li|h[1-4]|summary|div|tr|figcaption|blockquote)>", "\n", h)
    h = re.sub(r"<li[^>]*>", "- ", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    h = re.sub(r"[ \t]+", " ", h)
    h = re.sub(r"\n\s*\n\s*\n+", "\n\n", h)
    return "\n".join(line.strip() for line in h.splitlines()).strip()


def write_sitemap(pages: list[dict]) -> None:
    urls = []
    for p in sorted(pages, key=lambda x: (-x["priority"], x["path"])):
        if p["noindex"] or p["path"] == "/404.html":
            continue
        urls.append(f'  <url><loc>{abs_url(p["path"])}</loc><lastmod>{TODAY}</lastmod><changefreq>{p["changefreq"]}</changefreq><priority>{p["priority"]:.1f}</priority></url>')
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")


def write_llms(pages: list[dict]) -> None:
    S = SITE
    listed = [p for p in pages if not p["noindex"] and p["path"] != "/404.html"]
    facts = f"""- Business: {S['name']} (also "Crown Shisha")
- What: mobile shisha (hookah) catering for events: setup, attendants for the whole event, flavours, coals, cleanup
- Where: {S['region']}. Areas: {', '.join(a['name'] for a in S['areas'])}
- Events: corporate events, weddings (receptions, mehndi, sangeet, walima, engagements), birthdays, private parties, graduations, cultural and religious celebrations, brand activations
- Packages: {'; '.join(f"{p['name']}: {p['shishas']} shishas, {p['hours']} {p['hours_label'].lower()}, {p['staff']}" for p in CONTENT['packages'])}
- Pricing: quoted per event (depends on package, length, date and distance). Request a quote at {abs_url('/contact/')}
- Flavours ({len(FLAV['flavours'])}): {', '.join(f['name'] for f in FLAV['flavours'])}
- Phone: {S['phone_display']}
- Email: {S['email_public']}
- Hours for enquiries: {S['hours_display']}
- Age: service only for guests {S['legal_age']}+ (Ontario legal age)
- Booking: {abs_url('/contact/')}"""
    lines = [f"# {S['name']}", "", f"> {S['description']}", "", "## Key facts", "", facts, "", "## Pages", ""]
    lines += [f"- [{p['title']}]({abs_url(p['path'])}): {p['description']}" for p in listed]
    lines += ["", "## Optional", "", f"- [Full site content for language models]({abs_url('/llms-full.txt')})", f"- [Sitemap]({abs_url('/sitemap.xml')})", ""]
    (OUT / "llms.txt").write_text("\n".join(lines))

    full = [f"# {S['name']}: full site content", "", f"> {S['description']}", "", f"Last updated: {TODAY}", "", "## Key facts", "", facts, ""]
    for p in sorted(listed, key=lambda x: (-x["priority"], x["path"])):
        full += ["", "---", "", f"# {p['title']}", f"URL: {abs_url(p['path'])}", "", p["text"], ""]
    (OUT / "llms-full.txt").write_text("\n".join(full))


if __name__ == "__main__":
    built = build()
    print(f"Built {len(built)} pages into {OUT.relative_to(ROOT)}/")
