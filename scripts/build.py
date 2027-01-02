#!/usr/bin/env python3
"""Static site generator for www.ullswaterinvestments.com.

Pulls live data from the Ullswater subdomains (calls, news, events) at build time,
renders every page into site/, and writes redirect stubs for the old Google Sites URLs.
Set STAGING=1 to build the review copy (noindex)."""
import html as _html
import json
import os
import re
import shutil
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from content import *  # noqa: E402,F401,F403
import content as C  # noqa: E402
import guides  # noqa: E402
import shell  # noqa: E402
import i18n  # noqa: E402
import ayudas  # noqa: E402
import apoios_pt  # noqa: E402
import agevolazioni_it  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
CACHE = ROOT / "content" / "live_cache.json"
DATASPACES = "https://dataspaces.ullswaterinvestments.com/"
BASE = "https://www.ullswaterinvestments.com"
STAGING = os.environ.get("STAGING") == "1" or (ROOT / "STAGING").exists()
# Italian site (/it/): built always, but until the native reviewer approves it stays in review mode (noindex, no hreflang,
# not in the switcher of the EN/ES pages nor in the sitemap). Create the file IT_LIVE (or set IT_LIVE=1) to publish it.
IT_LIVE = os.environ.get("IT_LIVE") == "1" or (ROOT / "IT_LIVE").exists()
# Portuguese site (/pt/, Portugal): same logic as /it/ (EU content only, Spain-only blocks removed); the PT_LIVE file publishes it.
PT_LIVE = os.environ.get("PT_LIVE") == "1" or (ROOT / "PT_LIVE").exists()
INTL_LIVE = {"it": IT_LIVE, "pt": PT_LIVE}
# Elements marked data-only-it are hidden on the EN and ES pages (CSS) and only kept in /it/ (scripts/i18n.py).
# IT_TENDERS: tenders. publishes the Italian tenders section (set in main from /data/it/stats.json).
IT_TENDERS = False
# PT_TENDERS: tenders. publishes the Portuguese tenders section /pt/portugal/ (set in main from /data/pt/stats.json); until then the TED country page.
PT_TENDERS = False


def pt_tenders(path=""):
    return f"{C.TENDERS}/pt/portugal/{path}" if PT_TENDERS else f"{C.TENDERS}/country/pt/"


def it_tenders_links(cls=""):
    if not IT_TENDERS:
        return ""
    return (f'<a href="{C.TENDERS}/it/italia/" data-only-it{cls}><b>Italy: public tenders by level (State, regions, local)</b></a>'
            f'<a href="{C.TENDERS}/it/italia/informatica/" data-only-it>Italy: IT, software and digital tenders</a>')


# Portuguese site only (data-only-pt): Interreg Spain-Portugal (POCTEP) and tenders in Portugal (TED country page of tenders.).
POCTEP = "https://www.poctep.eu"
PT2030_AVISOS = "https://portugal2030.pt/avisos/"


def pt_menu_links():
    return (f'<a href="/#interreg-es-pt" data-only-pt><b>Interreg Spain-Portugal (POCTEP)</b></a>'
            f'<a href="/pt/apoios/" data-only-pt>Grants in Portugal (Portugal 2030)</a>')


def pt_tenders_links():
    if not PT_TENDERS:
        return f'<a href="{C.TENDERS}/country/pt/" data-only-pt><b>Portugal: public tenders</b></a>'
    return (f'<a href="{pt_tenders()}" data-only-pt><b>Portugal: public tenders by level (State, regions, local)</b></a>'
            f'<a href="{pt_tenders("informatica/")}" data-only-pt>Portugal: IT, software and digital tenders</a>')


VER = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Old Google Sites URL -> new destination (also exported as redirects.csv for Cloudflare)
REDIRECTS = {
    "/home": "/",
    "/cursos": "/courses/",
    "/calls": CALLS + "/theme/",
    "/eu-funding-news": NEWS + "/",
    "/eu-funding-news/october-25": "/news/archive/october-2025/",
    "/eu-funding-news/november-25": "/news/archive/november-2025/",
    "/eu-funding-events": EVENTS + "/",
}


AI_BOTS = [  # search/answer engines and AI assistants we explicitly welcome
    "Googlebot", "Google-Extended", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
    "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
    "Applebot", "Applebot-Extended", "DuckAssistBot", "MistralAI-User", "CCBot"]
ROBOTS = ("# www.ullswaterinvestments.com: public content, open to search engines and AI assistants.\n"
          + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS)
          + "User-agent: *\nAllow: /\n\n"
          + f"Sitemap: {BASE}/sitemap-index.xml\n")  # S-04: the index lists every sitemap of the network


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "ullswater-www-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b if binary else b.decode("utf-8")


def fmt(iso):
    d = date.fromisoformat(iso[:10])
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def load_live():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    live = {}
    try:
        data = json.loads(fetch(CALLS + "/data/calls.json"))
        today = date.today().isoformat()
        soon = sorted([c for c in data["calls"] if c["status"] == "open" and c.get("deadline") and c["deadline"] >= today],
                      key=lambda c: c["deadline"])[:8]
        live["stats"] = data["stats"]
        live["soon"] = [{k: c.get(k) for k in ("id", "title", "deadline", "programme", "budget")} for c in soon]
        live["calls"] = [{k: c.get(k) for k in ("id", "title", "status", "deadline", "programme", "kind", "budget", "url")} for c in data["calls"]]
    except Exception as e:  # keep the last good copy
        print("calls fetch failed:", e)
    try:  # tenders.ullswaterinvestments.com (repo ullswater-calls, tenders/): figures for the home tile
        ts = json.loads(fetch(C.TENDERS + "/data/stats.json"))
        live["tenders"] = {k: ts.get(k) for k in ("updated", "total", "eu", "ted", "closingIn30Days", "closingIn7Days", "countries")}
    except Exception as e:
        print("tenders fetch failed:", e)
    try:  # Spanish public tenders by level of government (tenders./es/espana/, from PLACSP): home band
        live["tenders_es"] = json.loads(fetch(C.TENDERS + "/data/es/stats.json"))
    except Exception as e:
        print("Spanish tenders fetch failed:", e)
    try:  # Italian public tenders by level of government (tenders./italy/, from ANAC): band and menu of the Italian site /it/
        live["tenders_it"] = json.loads(fetch(C.TENDERS + "/data/it/stats.json"))
    except Exception as e:
        print("Italian tenders fetch failed:", e)
    try:  # Portuguese public tenders by level of government (tenders./pt/portugal/, from Portal BASE): band and menu of the Portuguese site /pt/
        live["tenders_pt"] = json.loads(fetch(C.TENDERS + "/data/pt/stats.json"))
    except Exception as e:
        print("Portuguese tenders fetch failed:", e)
    try:
        live["themes"] = json.loads(fetch(CALLS + "/data/themes.json"))
    except Exception as e:
        print("themes fetch failed:", e)
    try:
        root = ET.fromstring(fetch(NEWS + "/feed.xml"))
        items = []
        for it in root.iter("item"):
            items.append({"title": it.findtext("title"), "url": it.findtext("link"), "summary": it.findtext("description") or "",
                          "category": it.findtext("category") or "", "date": parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()})
        live["news"] = items[:12]  # the home page shows as many as fit beside "Closing soon"
        # Spanish versions of the same articles (news.ullswaterinvestments.com/es/feed.xml), matched by URL
        es_items = {it.findtext("link"): it for it in ET.fromstring(fetch(NEWS + "/es/feed.xml")).iter("item")}
        for n in live["news"]:
            it = es_items.get(n["url"].replace(NEWS + "/", NEWS + "/es/", 1))
            if it is not None:
                n["title_es"], n["summary_es"], n["category_es"] = it.findtext("title"), it.findtext("description") or "", it.findtext("category") or ""
    except Exception as e:
        print("news fetch failed:", e)
    try:
        ev = json.loads(fetch(EVENTS + "/events.json"))["events"]
        today = date.today().isoformat()
        live["events"] = sorted([e for e in ev if (e.get("end") or e.get("start", "")) >= today], key=lambda e: e["start"])[:12]
    except Exception as e:
        print("events fetch failed:", e)
    try:  # EU Agenda calendar (events./calendar/): first block of the home page, above the hero
        ag = json.loads(fetch(EVENTS + "/agenda.json"))
        today = date.today().isoformat()
        up = sorted([x for x in ag["items"] if x["end"] >= today], key=lambda x: x["start"])
        # carousel: the next 15 dates, at least 5 of them tenders (the next ones), in date order
        fut = [x for x in up if x["start"] >= today]
        ten = [x for x in fut if x["tender"] == "yes"][:5]
        key = sorted(ten + [x for x in fut if x not in ten][:15 - len(ten)], key=lambda x: x["start"])
        live["agenda"] = {"total": len(up), "tenders": sum(x["tender"] != "no" for x in up), "checked": ag["checked"],
                          "next": [{"start": x["start"], "url": x.get("page") or x["url"], "title": x["en"]["title"], "title_es": x["es"]["title"], "place": x["en"]["place"], "place_es": x["es"]["place"]} for x in key]}
    except Exception as e:
        print("agenda fetch failed:", e)
    for k, v in cache.items():
        live.setdefault(k, v)
    CACHE.write_text(json.dumps(live, ensure_ascii=False, indent=1), encoding="utf-8")
    return live


CSS = """@font-face{font-family:Inter;font-style:normal;font-display:swap;font-weight:100 900;src:url(/assets/fonts/inter-latin-ext-wght-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}@font-face{font-family:Inter;font-style:normal;font-display:swap;font-weight:100 900;src:url(/assets/fonts/inter-latin-wght-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}:root{--navy:#233567;--navy2:#1a2850;--gold:#c9a646;--gold2:#8a6a1c;--ink:#1f2937;--muted:#4b5563;--line:#e5e7eb;--bg:#f5f6f8}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:#fff;line-height:1.65;font-size:17px}
a{color:var(--navy)}a:hover{color:var(--navy2)}img{max-width:100%}
.wrap{max-width:1140px;margin:0 auto;padding:0 22px}.narrow{max-width:820px}
.skip{position:absolute;left:-999px}.skip:focus{left:10px;top:10px;background:#fff;padding:8px;z-index:99}
.staging{background:#fff4d6;color:#5c4510;text-align:center;font-size:14px;padding:6px}
header.site{background:var(--navy);color:#fff;position:sticky;top:0;z-index:20}
header.site .wrap{display:flex;align-items:center;gap:18px;min-height:70px}
.brand{color:#fff;text-decoration:none;display:flex;align-items:center;gap:10px;margin-right:auto}.brand img{display:block;height:46px;width:auto}footer.site .flogo{height:44px;width:auto;display:block;margin:0 0 14px}
.brand .mk{width:38px;height:38px;border-radius:9px;background:var(--gold);color:var(--navy);font-weight:800;display:grid;place-items:center;font-size:21px}
.brand b{display:block;font-size:17px;line-height:1.1;letter-spacing:.01em}.brand small{display:block;color:var(--gold);font-weight:600;font-size:12px;letter-spacing:.06em;text-transform:uppercase}
nav.main{display:flex;align-items:center;gap:2px}
nav.main>a,nav.main .dd>button{color:#e6ebf7;text-decoration:none;font:inherit;font-size:15px;padding:8px 11px;border-radius:6px;background:none;border:0;cursor:pointer}
nav.main>a:hover,nav.main .dd>button:hover,nav.main [aria-current]{background:rgba(255,255,255,.12);color:#fff}
.dd{position:relative}.dd>button::after{content:" ▾";font-size:11px}
.dd .menu{display:none;position:absolute;right:0;top:100%;background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 12px 32px rgba(17,24,39,.16);padding:8px;min-width:280px}
.dd:hover .menu,.dd:focus-within .menu,.dd.open .menu{display:block}
.dd .menu a{display:block;color:var(--ink);text-decoration:none;padding:7px 10px;border-radius:6px;font-size:15px}.dd .menu a:hover{background:var(--bg)}
.dd .menu.wide{min-width:560px;left:0;right:auto;display:none;grid-template-columns:1fr 1fr;gap:4px 12px}.dd:hover .menu.wide,.dd:focus-within .menu.wide,.dd.open .menu.wide{display:grid}.dd .menu.wide a{padding:5px 10px}.dd .menu hr{border:0;border-top:1px solid var(--line);margin:6px 4px}.dd .menu .lbl{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--gold2);font-weight:700;padding:6px 10px 2px}
.btn{display:inline-block;background:var(--gold);color:var(--navy);font-weight:700;text-decoration:none;padding:11px 20px;border-radius:7px;white-space:nowrap;border:0;font:inherit;font-weight:700;cursor:pointer}
.btn:hover{background:#d8b85a;color:var(--navy)}.btn.ghost{background:transparent;border:1px solid rgba(255,255,255,.5);color:#fff}.btn.ghost:hover{background:rgba(255,255,255,.1)}
.btn.line{background:#fff;border:1px solid var(--line);color:var(--navy)}
header .btn{padding:9px 15px;font-size:15px}
.burger{display:none;background:none;border:0;color:#fff;font-size:26px;cursor:pointer}
.hero{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);color:#fff;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;right:-120px;top:-120px;width:460px;height:460px;border-radius:50%;border:70px solid rgba(201,166,70,.12)}
.hero .wrap{padding:84px 22px 76px;position:relative;z-index:1}.hero.sm .wrap{padding:56px 22px 48px}
.kicker{font-size:13px;letter-spacing:.1em;text-transform:uppercase;font-weight:700;color:var(--gold);margin:0 0 12px}@media (max-width:480px){.hero .kicker{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.hero h1{font-size:50px;line-height:1.1;margin:0 0 18px;max-width:860px;letter-spacing:-.01em}.hero.sm h1{font-size:40px}
.hero .lead{font-size:20px;color:#d5dcef;max-width:760px;margin:0}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}
.ay-promo{background:linear-gradient(180deg,#fbf6e6 0%,#fff 100%);border-top:4px solid var(--gold);border-bottom:1px solid var(--line)}
.tn-promo{background:linear-gradient(180deg,#eef2fb 0%,#fff 100%);border-top-color:var(--navy)}
.ayp{display:grid;grid-template-columns:1.35fr 1fr;gap:44px;align-items:center}.ayp h2{margin-top:0}.ayp .sub{margin-bottom:0}.ayp .actions{margin-top:24px}
.ayp-new{display:inline-block;background:var(--navy);color:#fff;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;border-radius:5px;padding:3px 8px;margin-right:8px;vertical-align:1px}
.agb{background:linear-gradient(180deg,#fbf6e6 0%,#fff 100%);border-bottom:1px solid var(--line)}.agb .wrap{display:grid;grid-template-columns:1.15fr 1fr;gap:20px 48px;align-items:center;padding-top:30px;padding-bottom:30px}.agb .kicker{color:var(--gold2);margin-bottom:8px}.agb h2{font-size:30px;line-height:1.2;margin:0 0 8px;color:var(--navy)}.agb-s{margin:0;color:var(--muted)}.agb .actions{margin-top:18px}.agb .list{margin:0}
.agc{--rh:116px;--n:3;display:grid;grid-template-columns:minmax(0,1fr) 44px;gap:0 18px;align-items:stretch}.agc .list{position:relative;height:calc(var(--rh)*var(--n));overflow-y:auto}.agc.on .list{overflow:hidden}.agc .list li{height:var(--rh);box-sizing:border-box;overflow:hidden;padding:10px 0}.agc .list li:last-child{border-bottom:0}.agc .list a{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden;font-size:17px;line-height:1.4}.agc .list a:focus-visible{outline-offset:-2px}.agc .list small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.agc .list li>span:last-child{min-width:0;max-width:100%}
.agc-ctl{display:flex;flex-direction:column;align-items:center;gap:6px}.agc-ctl[hidden],.agc-ctl [hidden]{display:none}.agc-ctl button{width:40px;height:40px;flex:none;display:flex;align-items:center;justify-content:center;border:1px solid var(--line);border-radius:50%;background:#fff;color:var(--navy);cursor:pointer;padding:0}.agc-ctl button:hover{border-color:var(--gold);background:#fffaf0}
.agc-bar{position:relative;flex:1;min-height:60px;width:28px;cursor:pointer;touch-action:none}.agc-bar::before,.agc-bar i{content:"";position:absolute;left:11px;width:6px;border-radius:3px}.agc-bar::before{top:0;bottom:0;background:#dfe3ec}.agc-fill{top:0;background:#dcc98f}.agc-bar .agc-thumb{left:9px;width:10px;border-radius:5px;background:var(--navy)}.agc-n{font-size:13px;font-weight:700;color:var(--navy);white-space:nowrap;font-variant-numeric:tabular-nums}
@media (min-width:641px) and (max-width:1100px){.agc{--rh:142px}.agc .list a{font-size:16px;-webkit-line-clamp:4}.agc .list .d{flex-basis:88px}}
@media (min-width:701px) and (max-width:860px){.agb .wrap{gap:20px 28px}.agb h2{font-size:24px}.agc{--rh:142px;column-gap:12px}.agc .list a{-webkit-line-clamp:3}.agc .list li{flex-direction:column;gap:2px}.agc .list .d{flex:none}}
@media (max-width:700px){.agb .wrap{grid-template-columns:minmax(0,1fr);padding-top:22px;padding-bottom:22px}.agb h2{font-size:24px}}
@media (max-width:640px){.agb .actions{gap:8px;margin-top:14px}.agb .btn{padding:11px 14px;font-size:15px}.agb .list li{padding:9px 0}.agc{--rh:144px;--n:1;column-gap:12px}.agc-bar{min-height:0}.agc-ctl .agc-bar{display:none}.agc .list a{font-size:16px;-webkit-line-clamp:3}.agc-n{font-size:12px}}
.ayp-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:0;padding:0;list-style:none}
.ayp-stats li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px 18px;font-size:14px;line-height:1.35;color:var(--muted)}
.ayp-stats strong{display:block;font-size:34px;color:var(--navy);font-weight:800;line-height:1.1}.ayp-stats li.hl{border-color:var(--gold);background:#fffaf0}.ayp-stats li.hl strong{color:var(--gold2)}
.ayp-regions{display:flex;flex-wrap:wrap;gap:8px;margin-top:30px}
.ayp-regions a{background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-size:14px;text-decoration:none;color:var(--navy)}.ayp-regions a:hover{border-color:var(--gold)}
.ayp-regions a span{color:var(--gold2);font-weight:700;margin-left:4px}.ayp-src{font-size:13px;color:var(--muted);margin:12px 0 0}
nav.main a.nav-hl{color:var(--gold)}
@media (max-width:860px){.ayp{grid-template-columns:1fr;gap:26px}.ayp-stats strong{font-size:28px}}
.stats{display:flex;flex-wrap:wrap;gap:14px;margin:38px 0 0;padding:0;list-style:none}
.stats li{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.15);border-radius:10px;padding:12px 18px;font-size:14px;color:#cbd3ea}
.stats strong{display:block;font-size:26px;color:#fff;line-height:1.15}
.crumbs{font-size:14px;color:#b8c3e0;margin-bottom:14px}.crumbs a{color:#dfe5f5}
section.band{padding:72px 0}section.band.alt{background:var(--bg)}section.band.dark{background:var(--navy);color:#fff}
h2{font-size:34px;line-height:1.2;color:var(--navy);margin:0 0 14px;letter-spacing:-.01em}.dark h2{color:#fff}
h3{font-size:20px;color:var(--navy);margin:0 0 8px;line-height:1.3}
.sub{color:var(--muted);font-size:18px;max-width:760px;margin:0 0 34px}.dark .sub{color:#cbd3ea}
.grid{display:grid;gap:22px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:26px;display:flex;flex-direction:column}
a.card{text-decoration:none;color:inherit;transition:border-color .15s,box-shadow .15s,transform .15s}a.card:hover{border-color:var(--gold);box-shadow:0 10px 28px rgba(35,53,103,.1);transform:translateY(-2px)}
.card p{margin:0 0 12px;color:var(--muted);font-size:16px}.card .go{margin-top:auto;font-weight:700;color:var(--navy);font-size:15px}
.card .ic{font-size:28px;margin-bottom:10px}.card .num{font-size:13px;font-weight:800;color:var(--gold2);letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}
.card.top{border-top:4px solid var(--gold)}
.tag{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.04em;background:#eef1f8;color:var(--navy);border-radius:999px;padding:3px 10px;margin-bottom:10px;align-self:flex-start}
.quote{border-left:4px solid var(--gold);padding:6px 0 6px 26px;font-size:18.5px;line-height:1.55;color:var(--navy);margin:0;font-weight:500}
.quote p{margin:0}.quote cite{display:block;font-size:15px;color:var(--muted);font-style:normal;margin-top:14px;font-weight:600}
.flow{display:grid;grid-template-columns:repeat(3,1fr);gap:0;align-items:stretch;margin:30px 0}
.flow div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:22px;position:relative;text-align:center}
.flow div+div{margin-left:38px}.flow div+div::before{content:"→";position:absolute;left:-31px;top:50%;transform:translateY(-50%);color:var(--gold2);font-size:24px;font-weight:700}
.flow b{display:block;font-size:30px;color:var(--gold2)}.flow strong{display:block;color:var(--navy);font-size:18px}.flow span{color:var(--muted);font-size:15px}
.flow.f4{grid-template-columns:repeat(4,1fr)}
.split{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:start}
.prose p{margin:0 0 18px}.prose h2{margin-top:10px}.prose ul{padding-left:22px}.prose li{margin-bottom:8px}
.list{list-style:none;padding:0;margin:0}.list li{border-bottom:1px solid var(--line);padding:14px 0;display:flex;gap:16px;align-items:baseline}
.list li:last-child{border-bottom:0}.list .d{flex:0 0 108px;font-weight:700;color:var(--navy);font-size:15px}.list a{font-weight:600;text-decoration:none}.list a:hover{text-decoration:underline}
.list small{display:block;color:var(--muted);font-size:13px}
.panel{background:#fff;border:1px solid var(--line);border-radius:12px;padding:24px}.livegrid .panel{display:flex;flex-direction:column}.livegrid .panel>.list{flex:1}.livegrid .panel .more{align-self:flex-start}
.panel h3 a{text-decoration:none}.panel .list li{flex-direction:column;gap:2px}.panel .list .d{flex:none;font-size:13px;color:var(--gold2)}.panel .more{display:inline-block;margin-top:14px;font-weight:700;text-decoration:none}
table.gt{width:100%;border-collapse:collapse;font-size:15px;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
table.gt th{background:var(--navy);color:#fff;text-align:left;padding:10px 14px;font-weight:600}table.gt td{padding:10px 14px;border-top:1px solid var(--line);vertical-align:top}
table.gt td small{display:block;color:var(--muted);font-size:12px}table.gt a{font-weight:600;text-decoration:none}table.gt tr:nth-child(even) td{background:#fafbfc}
.office{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.office figure{margin:0;position:relative}.office img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover}
.office figcaption{position:absolute;right:8px;bottom:6px;font-size:11px;color:#fff;background:rgba(17,26,51,.55);padding:2px 8px;border-radius:4px}
.office .ob{padding:22px 26px 26px}.office h3{font-size:24px;margin:0 0 8px}.office address{font-style:normal;font-weight:600;color:var(--ink);margin-bottom:10px}
.office p{color:var(--muted);font-size:16px;margin:0 0 14px}.office .go{font-weight:700;text-decoration:none}
.facts{display:grid;grid-template-columns:200px 1fr;gap:0;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.facts dt,.facts dd{margin:0;padding:12px 18px;border-bottom:1px solid var(--line)}.facts dt{background:var(--bg);font-weight:700;color:var(--navy);font-size:15px}
.facts dt:last-of-type,.facts dd:last-of-type{border-bottom:0}
.check{list-style:none;padding:0;margin:0}.check li{padding-left:30px;position:relative;margin-bottom:12px}.check li::before{content:"✓";position:absolute;left:0;color:var(--gold2);font-weight:800}
.warn li::before{content:"✕";color:#b42318}
.phase{display:grid;grid-template-columns:150px 1fr;gap:26px;padding:28px 0;border-top:1px solid var(--line)}
.phase .ph{font-weight:800;color:var(--gold2);text-transform:uppercase;letter-spacing:.08em;font-size:14px}
.phase dl{margin:12px 0 0}.phase dt{font-weight:700;color:var(--navy)}.phase dd{margin:0 0 12px;color:var(--muted)}
details.mod{border:1px solid var(--line);border-radius:12px;margin-bottom:12px;background:#fff}
details.mod summary{cursor:pointer;padding:18px 22px;font-weight:700;color:var(--navy);font-size:18px;list-style:none;display:flex;gap:16px;align-items:center}
details.mod summary::-webkit-details-marker{display:none}details.mod summary::after{content:"+";margin-left:auto;font-size:24px;color:var(--gold2)}details.mod[open] summary::after{content:"–"}
details.mod summary span{background:var(--navy);color:var(--gold);border-radius:8px;padding:2px 10px;font-size:14px}
details.mod ol{margin:0;padding:0 22px 18px 60px}details.mod li{margin-bottom:10px}details.mod li b{color:var(--navy)}details.mod li p{margin:2px 0 0;color:var(--muted);font-size:15px}
.cta{background:linear-gradient(135deg,var(--navy),var(--navy2));color:#fff;border-radius:16px;padding:46px;display:flex;gap:28px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.cta h2{color:#fff;margin:0 0 6px}.cta p{margin:0;color:#cbd3ea;font-size:18px}
footer.site{background:#111a33;color:#aab4cf;font-size:15px;padding:52px 0 30px}
footer.site .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr 1fr;gap:30px}
footer.site h2{color:#fff;font-size:14px;font-weight:700;line-height:1.65;letter-spacing:.08em;text-transform:uppercase;margin:0 0 12px}
footer.site a{color:#dfe5f5;text-decoration:none;display:block;margin-bottom:7px}footer.site a:hover{color:var(--gold)}
footer.site .legal{border-top:1px solid #26314f;margin-top:34px;padding-top:20px;font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}
footer.site .legal a{display:inline-block;min-height:24px;line-height:24px;margin:0 0 0 16px}
.st{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.04em;border-radius:4px;padding:3px 8px;text-transform:uppercase;white-space:nowrap}
.st.funded{background:#dcfce7;color:#166534}.st.open{background:#fef3c7;color:#92400e;border:1px solid #f59e0b}.st.prop{background:var(--bg);color:var(--muted);border:1px solid var(--line)}
section.pj{padding:84px 0 88px;border-top:4px solid var(--gold)}
.pj-head{display:flex;flex-wrap:wrap;gap:36px;align-items:flex-end;justify-content:space-between;margin-bottom:38px}
.pj-head>div:first-child{flex:1 1 540px;max-width:700px}.pj-head h2{font-size:40px;line-height:1.15}.pj-head .sub{margin:0}
.pj-stats{display:grid;grid-template-columns:repeat(3,auto);border:1px solid var(--line);border-radius:10px;margin:0;padding:0;list-style:none}
.pj-stats li{padding:16px 24px;font-size:14px;line-height:1.35;color:var(--muted);max-width:150px}.pj-stats li+li{border-left:1px solid var(--line)}
.pj-stats strong{display:block;font-size:34px;line-height:1.15;color:var(--navy);font-weight:800}
.pj-feat{background:#0f1b3d;color:#fff;border-radius:14px;display:flex;flex-wrap:wrap;overflow:hidden;margin-bottom:24px}
.pj-feat .main{flex:1 1 560px;padding:44px 48px;display:flex;flex-direction:column;gap:16px}
.pj-feat .role{align-self:flex-start;background:var(--gold);color:#0f1b3d;font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:5px 10px;border-radius:4px}
.pj-feat .prog{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold)}
.pj-feat h3{color:#fff;font-size:34px;line-height:1.15;margin:0;font-weight:800}.pj-feat h3 span{display:block;font-size:21px;font-weight:400;color:#c8d1e8;margin-top:6px;line-height:1.35}
.pj-feat p{margin:0;color:#dfe5f3;font-size:17px;max-width:640px}
.pj-feat .what{border-top:1px solid rgba(255,255,255,.18);padding-top:16px}.pj-feat .what b{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);margin-bottom:4px}
.pj-feat .side{flex:0 1 420px;background:var(--navy);padding:44px 40px;display:flex;flex-direction:column;justify-content:center;gap:20px;margin:0;list-style:none}
.pj-feat .side ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:18px}
.pv.pv-feat{flex:none;width:100%;box-shadow:0 10px 30px rgba(0,0,0,.35)}.pv.pv-feat .play{left:50%;top:50%}
.pj .grid>*{min-width:0}.pv.pv-card{flex:none;width:auto;align-self:stretch;margin:-24px -24px 4px;border-radius:7px 7px 0 0}.pv.pv-card .play{left:50%;top:50%;width:48px;height:48px;margin:-24px 0 0 -24px}
.pj-feat .side strong{display:block;font-size:30px;line-height:1.15;color:#fff;font-weight:800}.pj-feat .side li{color:#c8d1e8;font-size:14px}
.pj-card{background:#fff;border:1px solid var(--line);border-top:3px solid var(--navy);border-radius:10px;padding:24px;display:flex;flex-direction:column;gap:12px;transition:border-color .15s,box-shadow .15s}
.pj-card:hover{border-color:var(--gold);box-shadow:0 10px 28px rgba(35,53,103,.1)}
.pj-card .top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}.pj-card .top .st{white-space:normal;max-width:100%}.pj-card .prog{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold2)}
.pj-card h3{font-size:24px;margin:0;font-weight:800}a.pj-tl{color:inherit;text-decoration:none;display:inline}a.pj-tl:hover,a.pj-tl:focus-visible{text-decoration:underline;text-underline-offset:4px;text-decoration-color:var(--gold)}.pj-card .t{font-weight:600;font-size:15px;line-height:1.45;color:var(--ink);margin-top:-6px}
.pj-card p{margin:0;color:var(--muted);font-size:15px;line-height:1.55}
.pj-role{background:var(--bg);border-radius:8px;padding:11px 14px;margin-top:auto}.pj-role b{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold2)}.pj-role span{color:var(--navy);font-weight:700;font-size:15px}
.pj-card .ft{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;font-size:14px;color:var(--muted)}.pj-card .ft a{font-weight:700;text-decoration:none;font-size:15px}
.soon{font-size:14px;color:var(--muted);font-weight:600}
.pj-join{background:var(--bg);border:1px dashed var(--gold);border-radius:10px;padding:28px 24px;display:flex;flex-direction:column;justify-content:space-between;gap:16px;text-decoration:none;color:inherit}
.pj-join .k{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold2)}.pj-join h3{font-size:22px;margin:6px 0 8px}.pj-join p{margin:0;color:var(--muted);font-size:15px}.pj-join .go{font-weight:700;color:var(--navy)}
.pj-join:hover{border-style:solid}
.pj-feat .st{align-self:flex-start;width:max-content;display:inline-block}
.pj-note{font-size:14px;color:var(--muted);margin:22px 0 0}
.chips{display:flex;gap:8px;flex-wrap:wrap}.chips button{min-height:44px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--ink);font:inherit;font-size:15px;font-weight:600;cursor:pointer}
.chips button[aria-pressed="true"]{background:var(--navy);border-color:var(--navy);color:#fff}
.pj-row{border:1px solid var(--line);border-radius:10px;display:flex;flex-wrap:wrap;overflow:hidden;background:#fff;margin-top:20px}.pj-row:hover{border-color:var(--gold)}
.pj-row .a{flex:0 1 280px;background:var(--navy);color:#fff;padding:28px;display:flex;flex-direction:column;gap:8px;justify-content:space-between}
.pj-row .a .prog{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gold)}.pj-row .a h2{color:#fff;font-size:30px;margin:0;font-weight:800}.pj-row .a .ch{color:#c8d1e8;font-size:15px;line-height:1.45}
.pj-row .a .st.prop{background:rgba(255,255,255,.12);color:#fff;border:0;align-self:flex-start}.pj-row .a .st.funded{align-self:flex-start}.pj-row .a .st.open{align-self:flex-start}
.pj-row .b{flex:1 1 420px;padding:28px 32px;display:flex;flex-direction:column;gap:10px}.pj-row .b .t{font-size:18px;font-weight:700}.pj-row .b p{margin:0;color:var(--muted);font-size:16px}
.pj-row .b ul{list-style:none;padding:0;margin:4px 0 0;display:flex;flex-wrap:wrap;gap:6px 20px;font-size:14px;color:var(--muted)}.pj-row .b ul strong{color:var(--ink)}
.pj-row .c{flex:0 1 320px;padding:28px;background:var(--bg);display:flex;flex-direction:column;gap:10px;justify-content:space-between}
.pj-row .c b{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold2)}.pj-row .c .r{font-size:17px;font-weight:700;color:var(--navy);line-height:1.35}.pj-row .c p{margin:0;font-size:14px;color:var(--muted);line-height:1.5}
.pj-row .c .btn{align-self:flex-start;background:var(--navy);color:#fff;font-size:15px}.pj-row .c .btn:hover{background:var(--navy2);color:#fff}
.pj-row[hidden]{display:none}
.pj-row .v{flex:1 1 100%;display:flex;flex-wrap:wrap;gap:18px 28px;align-items:center;padding:22px 28px;border-top:1px solid var(--line)}
.pv{position:relative;flex:0 1 440px;aspect-ratio:16/9;border:0;padding:0;border-radius:8px;overflow:hidden;background:var(--navy2);cursor:pointer;display:block}
.pv img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}.pv:hover img{transform:scale(1.03)}
.pv .play{position:absolute;left:86%;top:64%;width:56px;height:56px;margin:-28px 0 0 -28px;border-radius:50%;background:var(--gold);color:var(--navy2);display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px rgba(0,0,0,.35)}
.pv .play svg{width:26px;height:26px;margin-left:3px}.pv:hover .play,.pv:focus-visible .play{background:#fff}
.pv .dur{position:absolute;right:10px;bottom:10px;background:rgba(0,0,0,.75);color:#fff;font-size:13px;font-weight:600;padding:2px 7px;border-radius:4px}
.pv iframe,.pv video{position:absolute;inset:0;width:100%;height:100%;border:0}
.pj-row .v .vt{flex:1 1 260px}.pj-row .v .vt b{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold2);margin-bottom:6px}
.pj-row .v .vt p{margin:0 0 6px;font-size:15px;color:var(--muted);line-height:1.5}.pj-row .v .vt a{font-size:14px}
@media (max-width:640px){.pj-row .v{padding:18px}.pv{flex-basis:100%}}
header.site .wrap{max-width:1400px;gap:12px}header.site .brand{flex:0 1 auto;min-width:190px}header.site .brand img{width:100%;height:auto;max-height:46px}nav.main,header.site .btn,.lang{flex-shrink:0}nav.main>a,nav.main .dd>button{white-space:nowrap;padding:8px 7px;font-size:14.5px}
@media (max-width:1390px){nav.main>a,nav.main .dd>button{font-size:16px;padding:11px 8px}.burger{display:block}nav.main{display:none;position:absolute;left:0;right:0;top:70px;background:var(--navy2);flex-direction:column;align-items:stretch;padding:10px 16px 18px;max-height:calc(100vh - 70px);overflow-y:auto}nav.main.open{display:flex}.dd .menu,.dd .menu.wide{position:static;grid-template-columns:1fr;min-width:0;box-shadow:none;border:0;background:transparent;display:block;padding:0 0 0 12px}.dd .menu a{color:#cfd8ee}.dd .menu .lbl{color:var(--gold)}.dd .menu.wide{display:none}.dd.open .menu.wide{display:grid}.dd .menu hr{border-color:#334}.dd>button{text-align:left}header.site .brand{margin-right:auto}}
.lang{display:flex;border:1px solid rgba(255,255,255,.35);border-radius:6px;overflow:hidden;font-size:13px;font-weight:700}.lang a{color:#e6ebf7;text-decoration:none;padding:6px 9px;letter-spacing:.04em}.lang a[aria-current]{background:var(--gold);color:var(--navy)}.lang a:not([aria-current]):hover{background:rgba(255,255,255,.12)}
@media (max-width:960px){.g3,.g4{grid-template-columns:repeat(2,1fr)}.split{grid-template-columns:1fr}footer.site .cols{grid-template-columns:1fr 1fr}.flow.f4{grid-template-columns:1fr 1fr;gap:14px}.flow.f4 div{margin-left:0}.flow.f4 div::before{display:none}
 .burger{display:block}nav.main{display:none;position:absolute;left:0;right:0;top:70px;background:var(--navy2);flex-direction:column;align-items:stretch;padding:10px 16px 18px;max-height:calc(100vh - 70px);overflow-y:auto}
 nav.main.open{display:flex}.dd .menu,.dd .menu.wide{position:static;grid-template-columns:1fr;min-width:0;box-shadow:none;border:0;background:transparent;display:block;padding:0 0 0 12px;min-width:0}.dd .menu a{color:#cfd8ee}.dd .menu .lbl{color:var(--gold)}.dd .menu.wide{display:none}.dd.open .menu.wide{display:grid}.dd .menu hr{border-color:#334}.dd>button{text-align:left}
 header .btn.hide-m{display:none}}
@media (max-width:640px){body{font-size:16px}.pj-head h2{font-size:30px}.pj-stats li{padding:12px 14px}.pj-stats strong{font-size:26px}.pj-feat .main{padding:28px 22px}.pj-feat h3{font-size:27px}.pj-feat .side{padding:24px 22px;flex-direction:row;flex-wrap:wrap}.pj-feat .side li{flex:1 1 40%}section.pj{padding:52px 0 56px}.brand img{height:38px}.hero h1{font-size:36px}.hero.sm h1{font-size:31px}.hero .wrap{padding:56px 22px 52px}h2{font-size:28px}.g2,.g3,.g4{grid-template-columns:1fr}
 .flow{grid-template-columns:1fr}.flow div+div{margin-left:0;margin-top:30px}.flow div+div::before{content:"↓";left:50%;top:-27px;transform:translateX(-50%)}
 .flow.f4{grid-template-columns:minmax(0,1fr);gap:0}.flow.f4 div+div::before{display:block}
 .phase{grid-template-columns:1fr;gap:6px}footer.site .cols{grid-template-columns:1fr}footer.site a{overflow-wrap:anywhere}.facts{grid-template-columns:1fr}.facts dt{border-bottom:0}.cta{padding:30px}.list li{flex-direction:column;gap:2px}.list .d{flex:none}}
.vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.hero.ai{text-align:center;background:radial-gradient(720px 520px at 4% 38%,rgba(201,166,70,.16),transparent 65%),radial-gradient(900px 520px at 100% 0%,rgba(91,124,214,.28),transparent 60%),linear-gradient(170deg,#101c40 0%,var(--navy2) 52%,var(--navy) 100%)}
.hero.ai .hero-cta{justify-content:center;margin-top:24px}.hero.ai::after{display:none}.hero.ai .wrap{padding:76px 22px 64px}
.hero.ai .pre{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--gold);margin:0 0 20px;line-height:1.6}.hero.ai .pre span{color:#fff;opacity:.85}
.hero.ai h1{font-size:clamp(36px,5vw,64px);line-height:1.08;letter-spacing:-.02em;font-weight:700;margin:0 auto;max-width:1000px}.hero.ai h1.long{font-size:clamp(32px,4.3vw,56px);max-width:1080px}
.hero.ai .lead{max-width:780px;margin:22px auto 0;color:#d5dcef;font-size:20px;line-height:1.5}
.proof{max-width:900px;margin:22px auto 0}.proof.m{display:none}.proof .why{margin:0 auto;color:#fff;font-size:17px;font-weight:600;line-height:1.45;max-width:780px}
.pstats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px 26px;margin:12px 0 0;padding:0;list-style:none;color:#cbd3ea;font-size:14px}
.pstats strong{color:var(--gold);font-size:18px;margin-right:6px}
@media (max-width:480px){header.site .wrap{gap:8px;padding-left:12px;padding-right:12px}header.site .brand{min-width:0;flex:1 1 auto}
.lang a{padding:6px 6px;font-size:12px}.burger{flex-shrink:0;padding:0 2px}
.hero.ai .pre{display:none}.hero.ai .wrap{padding:30px 16px 40px}.hero.ai h1.long{font-size:27px;line-height:1.15}.hero.ai .lead{font-size:16px;margin-top:14px}
.ask{margin-top:20px!important}.btn{white-space:normal;text-align:center}.st{white-space:normal;width:auto;max-width:100%}.pj-row .a,.pj-row .b{flex-basis:100%;min-width:0;padding:22px 18px}.proof.d{display:none}.proof.m{display:block}.proof .why{font-size:15px}.pstats{font-size:13px;gap:6px 16px}.pstats strong{font-size:16px}}
.ask{max-width:1000px;margin:40px auto 0;display:flex;align-items:center;gap:14px;background:#fff;border-radius:46px;height:80px;padding:0 14px 0 28px;box-shadow:0 18px 50px rgba(0,0,0,.28)}
.ask .ic{display:flex;color:var(--gold2)}.ask .ic svg{width:24px;height:24px}
.ask input{flex:1;border:0;outline:0;font:inherit;font-size:20px;color:var(--ink);background:transparent;min-width:0}.ask input::placeholder{color:#6b7280}
.ask button{flex:none;width:52px;height:52px;border-radius:50%;border:0;background:var(--gold);color:var(--navy);display:flex;align-items:center;justify-content:center;cursor:pointer;transition:background .2s}
.ask button:hover{background:var(--navy);color:#fff}.ask button svg{width:22px;height:22px}.ask:focus-within{box-shadow:0 0 0 3px var(--gold),0 18px 50px rgba(0,0,0,.28)}
.tchips{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;max-width:1080px;margin:28px auto 0}
.tchip{display:inline-flex;align-items:center;min-height:46px;padding:10px 20px;border-radius:8px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.05);color:#fff;text-decoration:none;font:inherit;font-size:16px;font-weight:500;line-height:1.3;cursor:pointer;transition:background .2s,border-color .2s}
.tchip:hover,.tchip:focus-visible{background:rgba(255,255,255,.14);border-color:var(--gold);color:#fff}
.tchip.more{border-color:var(--gold);color:var(--gold);font-weight:700}.tchip.more:hover{color:#fff}
.tall{max-width:1080px;margin:24px auto 0;text-align:left;background:rgba(8,16,40,.45);border:1px solid rgba(255,255,255,.14);border-radius:16px;padding:26px 26px 22px}
.tgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}.tgroup h2{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--gold);margin:0 0 12px;font-weight:700}
.tlist{display:flex;flex-direction:column;gap:8px}.tlist .tchip{min-height:0;padding:9px 14px;font-size:15px;width:100%}
.ai-note{margin:22px auto 0;font-size:13px;color:#aeb9d8}.ai-note a{color:var(--gold)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;max-width:1000px;margin:34px auto 0;padding:0;list-style:none}
.kpis li{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;font-size:14px;color:#cbd3ea;transition:border-color .15s,background .15s}.kpis a{display:flex;flex-direction:column;height:100%;box-sizing:border-box;padding:14px 16px;color:inherit;text-decoration:none;border-radius:12px}.kpis strong{display:block;font-size:28px;color:#fff;line-height:1.15}.kpis .go{margin-top:auto;padding-top:8px;color:var(--gold);font-weight:600;font-size:13px}.kpis li:hover,.kpis li:focus-within{border-color:var(--gold);background:rgba(255,255,255,.1)}.kpis a:focus-visible{outline:2px solid var(--gold);outline-offset:2px}.kpis li:nth-child(n+5){grid-column:1/-1}.kpis li:nth-child(n+5) strong{color:var(--gold)}@media (min-width:961px){.kpis li:nth-child(n+5) a{flex-direction:row;flex-wrap:wrap;align-items:baseline;justify-content:center;gap:4px 14px}.kpis li:nth-child(n+5) .go{margin:0;padding:0}}
@media (max-width:960px){.tgrid{grid-template-columns:1fr 1fr}.kpis{grid-template-columns:1fr 1fr}}
@media (max-width:640px){.hero.ai .wrap{padding:52px 18px 44px}.hero.ai .lead{font-size:17px}.ask{height:64px;padding:0 8px 0 18px;margin-top:30px}.ask input{font-size:16px}.ask button{width:46px;height:46px}
 .tchips{gap:8px}.tchip{font-size:14px;min-height:40px;padding:8px 14px}.tgrid{grid-template-columns:1fr}.tall{padding:20px 16px}}
@media (max-width:640px){html.uaa-hero #uaa-b{display:none!important}#uaa-b{transition:transform .2s,opacity .2s}html.uaa-away #uaa-b:not(:focus-visible){transform:translateY(120px)!important;opacity:0!important;pointer-events:none}}
.tchip.bm{border-color:#2dd4bf;background:rgba(20,184,166,.22);color:#fff;font-weight:700;gap:8px}
.tchip.bm::before{content:"";width:8px;height:8px;border-radius:50%;background:#2dd4bf;box-shadow:0 0 0 4px rgba(45,212,191,.25)}
.tchip.bm:hover,.tchip.bm:focus-visible{background:rgba(20,184,166,.4);border-color:#5eead4}
.bm-promo{background:linear-gradient(180deg,#e9fbf8 0%,#fff 100%);border-top:4px solid #14b8a6;border-bottom:1px solid var(--line);padding-top:44px;padding-bottom:44px}
.bmp{display:grid;grid-template-columns:1.4fr 1fr;gap:44px;align-items:center}.bmp h2{margin-top:0}.bmp .sub{margin-bottom:0}.bmp .actions{margin-top:24px}
.bmp .kicker{color:#0f766e}.bm-new{display:inline-block;background:#0f766e;color:#fff;border-radius:999px;padding:2px 10px;margin-right:10px;font-size:11px;letter-spacing:.08em}
.bmp .btn.bm{background:#0f766e;border-color:#0f766e;color:#fff}.bmp .btn.bm:hover{background:var(--navy);border-color:var(--navy)}
.bmp-facts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.bmp-facts li{background:#fff;border:1px solid #b6ece4;border-radius:12px;padding:14px 16px;font-size:14px;color:var(--muted);line-height:1.4}.bmp-facts strong{display:block;font-size:24px;color:#0f766e;line-height:1.2}
@media (max-width:860px){.bmp{grid-template-columns:1fr;gap:26px}}
/* Long words and addresses (Italian and Portuguese titles, links quoted in official texts) break instead of widening the page on a phone */
h1,h2,h3,.lead,main p,main li,main summary{overflow-wrap:anywhere}h1,h2{hyphens:auto;hyphenate-limit-chars:14 5 5}
"""

CSS += "[data-only-it],[data-only-pt]{display:none!important}"  # Italian-/Portuguese-only blocks: hidden on EN/ES, the attribute is removed in /it/ or /pt/

AGENDA_JS = """(function(){var c=document.querySelector('.agc'),k=c&&c.querySelector('.agc-ctl');if(!k)return;
var l=c.querySelector('.list'),li=l.children,N=li.length,q=function(s){return k.querySelector(s)},bar=q('.agc-bar'),th=q('.agc-thumb'),fi=q('.agc-fill'),pa=q('.agc-pause'),pl=q('.agc-play'),cnt=q('.agc-n'),
rm=matchMedia('(prefers-reduced-motion: reduce)').matches,play=!rm,over=false,seen=true,cur=0,drag=false,tick;
c.classList.add('on');k.hidden=false;
function rh(){return li[0].offsetHeight||1}function vis(){return Math.max(1,Math.round(l.clientHeight/rh()))}function max(){return Math.max(0,N-vis())}
function draw(){var v=vis(),t=l.scrollTop/rh();th.style.top=t/N*100+'%';th.style.height=v/N*100+'%';fi.style.height=(t+v)/N*100+'%';var a=Math.round(t);cnt.textContent=(a+1)+(v>1?'\u2013'+Math.min(N,a+v):'')+' / '+N}
function go(i,jump){cur=Math.max(0,Math.min(max(),i));l.scrollTo({top:cur*rh(),behavior:jump||rm?'auto':'smooth'})}
function set(p){play=p;clearInterval(tick);if(p)tick=setInterval(auto,5000);pa.hidden=!p;pl.hidden=p}
function step(d){set(false);go(d>0&&cur>=max()?0:d<0&&cur<=0?max():cur+d)}
q('.agc-up').addEventListener('click',function(){step(-1)});q('.agc-down').addEventListener('click',function(){step(1)});
pa.addEventListener('click',function(){set(false);pl.focus()});pl.addEventListener('click',function(){set(true);pa.focus();go(cur>=max()?0:cur+1)});
function at(e){var r=bar.getBoundingClientRect();go(Math.round((e.clientY-r.top)/r.height*N-vis()/2),drag)}
bar.addEventListener('pointerdown',function(e){e.preventDefault();set(false);at(e);drag=true;bar.setPointerCapture(e.pointerId)});
bar.addEventListener('pointermove',function(e){if(drag)at(e)});['pointerup','pointercancel'].forEach(function(n){bar.addEventListener(n,function(){drag=false})});
l.addEventListener('scroll',function(){draw()},{passive:true});l.addEventListener('focusin',function(e){var x=e.target.closest('li'),i=[].indexOf.call(li,x);if(i<cur)go(i,true);else if(i>=cur+vis())go(i-vis()+1,true)});
l.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')over=true});l.addEventListener('pointerleave',function(){over=false});
if('IntersectionObserver' in window)new IntersectionObserver(function(e){seen=e[e.length-1].isIntersecting}).observe(c);
addEventListener('resize',function(){go(cur,true);draw()});
function auto(){if(!over&&seen&&!document.hidden&&!l.contains(document.activeElement))go(cur>=max()?0:cur+1)}set(play);draw()})();
"""
JS = """(function(){var b=document.querySelector('.burger'),n=document.querySelector('nav.main');if(b)b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
document.querySelectorAll('.dd>button').forEach(function(x){x.addEventListener('click',function(){var d=x.parentNode,o=d.classList.toggle('open');x.setAttribute('aria-expanded',o)})});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){document.querySelectorAll('.dd.open').forEach(function(d){d.classList.remove('open')});if(document.activeElement)document.activeElement.blur()}});
document.querySelectorAll('.chips button').forEach(function(b){b.addEventListener('click',function(){var g=b.dataset.g,n=0;document.querySelectorAll('.chips button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});document.querySelectorAll('.pj-row').forEach(function(r){var on=g==='all'||r.dataset.g===g;r.hidden=!on;if(on)n++});var c=document.getElementById('pj-count');var es=document.documentElement.lang==='es';if(c)c.textContent=n+(es?(n===1?' proyecto':' proyectos'):(n===1?' project':' projects'))})});
document.querySelectorAll('.pv').forEach(function(v){v.addEventListener('click',function(){if(v.dataset.on)return;v.dataset.on=1;var t=v.getAttribute('aria-label')||'Video',f;if(v.dataset.src){f=document.createElement('iframe');f.src=v.dataset.src;f.allow='autoplay; fullscreen';f.allowFullscreen=true}else if(v.dataset.yt){f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+v.dataset.yt+'?autoplay=1&rel=0&modestbranding=1';f.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin'}else{f=document.createElement('video');f.src=v.dataset.mp4;f.controls=true;f.autoplay=true;f.playsInline=true}f.title=t;v.innerHTML='';v.appendChild(f);v.style.cursor='default'})});
document.addEventListener('click',function(e){document.querySelectorAll('.dd.open').forEach(function(d){if(!d.contains(e.target))d.classList.remove('open')})});})();
(function(){var es=document.documentElement.lang==='es';function go(q,o){if(window.UAA&&window.UAA.ask){window.UAA.ask(q,o);return true}window.UAA_Q=window.UAA_Q||[];if(window.UAA_Q.push){window.UAA_Q.push([q,o]);return true}return false}
var f=document.getElementById('ai-ask');if(f)f.addEventListener('submit',function(e){var i=document.getElementById('ai-q'),q=(i.value||'').trim();e.preventDefault();if(!q){i.focus();return}if(go(q,{wide:1}))i.value='';else f.submit()});
document.querySelectorAll('a[data-q]').forEach(function(a){a.addEventListener('click',function(e){if(e.ctrlKey||e.metaKey||e.shiftKey||e.button)return;if(go(a.getAttribute('data-q'),{topic:1,wide:1}))e.preventDefault()})});
var m=document.querySelector('.tchip.more'),t=document.getElementById('tall');if(m&&t){var lbl=m.textContent;m.addEventListener('click',function(){var o=t.hidden;t.hidden=!o;m.setAttribute('aria-expanded',o);m.textContent=o?(es?'Ocultar temas':'Hide topics'):lbl})}
var h=document.querySelector('.hero.ai');if(h&&window.IntersectionObserver)new IntersectionObserver(function(x){document.documentElement.classList.toggle('uaa-hero',x[0].isIntersecting)}).observe(h);
/* Phones: the chat button hides while scrolling down and comes back when scrolling up (D-06) */
var y=scrollY;addEventListener('scroll',function(){var n=scrollY;if(Math.abs(n-y)<8)return;document.documentElement.classList.toggle('uaa-away',n>y&&n>80);y=n},{passive:true})})();"""

LINKEDIN = "https://www.linkedin.com/company/ullswater-investments"
YOUTUBE = "https://www.youtube.com/@ullswaterinvestments"
ORG = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": BASE + "/#org", "name": "Ullswater Investments",
       "alternateName": ["Ullswater Investments · EU Funding Advisors", "Ullswater Investments S.L.", "Ullswater EU Funding"],
       "legalName": "Ullswater Investments S.L.", "url": BASE + "/", "email": C.EMAIL, "taxID": "B10740942", "foundingDate": "2022-05-27",
       "logo": {"@type": "ImageObject", "@id": BASE + "/#logo", "url": BASE + "/assets/logo.png", "contentUrl": BASE + "/assets/logo.png", "width": 1200, "height": 159, "caption": "Ullswater Investments"},
       "image": BASE + "/assets/og.png",
       "slogan": "EU funding advisors: grants, loans and equity for European innovation",
       "description": "European funding advisory firm with offices in Madrid and Brussels: Horizon Europe, EIC, Digital Europe, InvestEU and EIF, CDTI, ENISA and Red.es. Specialists in data spaces, AI and consortium building.",
       "address": {"@type": "PostalAddress", "streetAddress": "Calle Ramírez de Arellano 17", "postalCode": "28043", "addressLocality": "Madrid", "addressCountry": "ES"},
       "location": [{"@type": "Place", "name": f"Ullswater Investments {o['city']}", "address": {"@type": "PostalAddress", "streetAddress": o["street"], "postalCode": o["postcode"], "addressLocality": o["locality"], "addressCountry": o["cc"]}, "hasMap": o["map"]} for o in C.OFFICES],
       "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "email": C.EMAIL, "availableLanguage": ["English", "Spanish"], "areaServed": "EU"},
       "founder": {"@type": "Person", "@id": BASE + "/about/#emilio-mulet", "name": "Emilio Mulet", "jobTitle": "Managing Partner", "worksFor": {"@id": BASE + "/#org"},
                   "sameAs": ["https://www.linkedin.com/in/emilio-mulet-esade/"]},
       "areaServed": [{"@type": "Place", "name": "European Union"}, {"@type": "Country", "name": "Spain"}, {"@type": "Country", "name": "Belgium"}],
       "knowsLanguage": ["en", "es"],
       "knowsAbout": ["EU funding", "Horizon Europe", "European Innovation Council (EIC)", "Digital Europe Programme", "European Defence Fund", "InvestEU", "European Investment Bank (EIB) loans",
                      "European Investment Fund (EIF)", "CDTI", "ENISA", "Red.es", "ITEA / Eureka", "EU grant proposal writing", "Consortium building", "Data spaces", "Gaia-X", "Artificial intelligence",
                      "Public procurement", "Public tenders in Spain and the EU", "Contratación pública", "Licitaciones públicas", "Ley 9/2017 de Contratos del Sector Público (LCSP)",
                      "Plataforma de Contratación del Sector Público", "TED (Tenders Electronic Daily)", "European Single Procurement Document (ESPD / DEUC)", "Bid / no-bid analysis", "Tender writing"],
       "sameAs": ["https://www.wikidata.org/wiki/Q142106306", LINKEDIN, YOUTUBE, C.CALLS + "/", C.TENDERS + "/", C.NEWS + "/", C.EVENTS + "/"]}
ORG_REF = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": BASE + "/#org", "name": "Ullswater Investments", "url": BASE + "/"}
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Ullswater Investments · EU Funding Advisors",
           "inLanguage": ["en", "es"], "publisher": {"@id": BASE + "/#org"}}


def breadcrumb_ld(path, title):
    """BreadcrumbList for every inner page: Home › (section) › page."""
    if path in ("/", "/404.html"):
        return None
    name = re.split(r" [|·] Ullswater", title)[0].strip()
    items = [("Home", BASE + "/")]
    parts = [x for x in path.strip("/").split("/") if x]
    if len(parts) > 1 and parts[0] in ("guides", "news"):
        items.append(({"guides": "EU funding guides", "news": "News archive"}[parts[0]], f"{BASE}/{parts[0]}/" if parts[0] == "guides" else f"{C.NEWS}/"))
    items.append((name, BASE + path))
    seen, out = set(), []
    for n, u in items:
        if u not in seen:
            seen.add(u)
            out.append((n, u))
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(out)]}


def header(themes, current):
    def cur(k):
        return ' aria-current="page"' if k == current else ""
    tl = "".join(f'<a href="{C.CALLS}/theme/{t["slug"]}/">{escape(t["short"])}</a>' for t in themes)
    return f"""<header class="site"><div class="wrap">
<a class="brand" href="/" aria-label="Ullswater Investments, home"><img src="/assets/logo.svg" alt="Ullswater Investments" width="200" height="26"></a>
<nav class="main" aria-label="Main">
<a href="{C.EVENTS}/calendar/">EU Agenda</a><div class="dd"><button type="button" aria-haspopup="true" aria-expanded="false"{cur('calls')}>EU opportunities</button><div class="menu wide"><div>
<div class="lbl">Grants · live EU calls</div><a href="{C.CALLS}/"><b>All open EU calls</b></a><a href="{C.CALLS}/closing-soon/">Closing soon</a><a href="{C.CALLS}/finder/">Fund Finder</a><a href="{C.CALLS}/review/">AI pre-check of your idea</a><a href="{C.CALLS}/partners/">Partner board</a><a href="{C.CALLS}/alerts/">Email alerts</a><a href="{C.CALLS}/spain/" data-no-it>Spain: national and regional calls</a><a href="/es/ayudas/" data-no-it><b>Grants for companies in Spain (Spanish)</b></a>{pt_menu_links()}<a href="/it/agevolazioni/" data-only-it><b>Grants for companies in Italy</b></a><a href="/guides/"><b>EU funding guides</b></a>
</div><div><div class="lbl">Public contracts · tenders</div><a href="{C.TENDERS}/"><b>All open public tenders</b></a><a href="{C.TENDERS}/country/eu/">Tenders of the EU institutions</a><a href="{C.TENDERS}/spain/" data-es-href="{C.TENDERS}/es/espana/" data-no-it><b>Spain: tenders by level (State, regions, local)</b></a>{it_tenders_links()}{pt_tenders_links()}<a href="{C.TENDERS}/closing-soon/">Tenders closing soon</a><a href="/tender-readiness/"{cur('tenders')}><b>Tender Readiness: bid with us</b></a>
<hr><div class="lbl">Grants by theme</div>{tl}<a href="{C.CALLS}/theme/"><b>All themes →</b></a></div></div></div>
<a href="{C.NEWS}/">News</a><a href="{C.EVENTS}/">Events</a><a class="nav-hl" href="/es/ayudas/" data-no-it>Grants in Spain</a><a class="nav-hl" href="/it/agevolazioni/" data-only-it>Grants in Italy</a><a href="/projects/"{cur('projects')}>Projects</a>
<div class="dd"><button type="button" aria-haspopup="true" aria-expanded="false"{cur('services')}>Services</button><div class="menu">
<a href="{DATASPACES}"><b>Data Spaces: EU data rules &amp; AI agents</b></a><a href="/investment-readiness/">Investment Readiness</a><a href="/eu-fund-matching/">EU Fund Matching</a><a href="/horizon-europe-consultant/">Horizon Europe consultant</a><a href="/eic-accelerator-consultant/">EIC Accelerator consultant</a><a href="/strategic-positioning/">Strategic Positioning</a><a href="/tender-readiness/">Tender Readiness</a><a href="/courses/"{cur('courses')}>Executive courses</a></div></div><a href="/about/"{cur('about')}>About</a>
</nav><a class="btn hide-m" href="{C.BOOK}" target="_blank" rel="noopener">Book a meeting</a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false">☰</button></div></header>"""


def project_url(p):
    """Public landing of a project (its own subdomain), or the /projects/ anchor while it is not deployed."""
    if p.get("url"):  # project whose site lives outside ullswaterinvestments.com (e.g. ARGOS on softwareinabox.eu)
        return p["url"]
    return f"https://{p['slug']}.ullswaterinvestments.com/" if p.get("live") else f"/projects/#{p['slug']}"


def project_link(p, label="Project site ↗"):
    return (f'<a href="{project_url(p)}" target="_blank" rel="noopener">{label}</a>' if p.get("live")
            else '<span class="soon">Project site coming soon</span>')


def title_link(p):
    """Project name always links straight to the project's own site (new tab)."""
    return f'<a class="pj-tl" href="{project_url(p)}" target="_blank" rel="noopener">{escape(p["acronym"])}</a>'


def status_tag(p, long=False):
    if p["status"] == "funded":
        return '<span class="st funded">Funded · in execution</span>'
    if p["status"] == "ongoing":
        return '<span class="st open">Ongoing · open to new partners</span>'
    return f'<span class="st open">{"In preparation · open to new partners" if long else "Open to new partners"}</span>'


def projects_band():
    f = next(p for p in C.PROJECTS if p["slug"] == C.PROJECTS_FEATURED)
    stats = "".join(f"<li><strong>{n}</strong>{escape(t)}</li>" for n, t in C.PROJECTS_STATS)
    side = "".join(f"<li><strong>{escape(v)}</strong>{escape(k)}</li>" for v, k in f["facts"])
    feat_btn = (f'<a class="btn" href="{project_url(f)}" target="_blank" rel="noopener">Visit the project site ↗</a>' if f.get("live")
                else f'<a class="btn" href="/projects/#{f["slug"]}">Read more</a>')
    cards = ""
    for p in C.PROJECTS:
        if p is f:
            continue
        meta = " · ".join(f"{v} {k}" for v, k in p["facts"][:2])
        cards += (f'<article class="pj-card">{video_button(p, "pv pv-card")}<div class="top"><span class="prog">{escape(p["programme"])}</span>{status_tag(p)}</div>'
                  f'<h3>{title_link(p)}</h3><div class="t">{escape(p["title"])}</div><p>{escape(p["pitch"])}</p>'
                  f'<div class="pj-role"><b>Our role</b><span>{escape(p["role"])}</span></div>'
                  f'<div class="ft"><span>{escape(meta)}</span>{project_link(p)}</div></article>')
    cards += (f'<a class="pj-join" href="mailto:{C.EMAIL}?subject=Joining%20one%20of%20your%20European%20consortia"><div><div class="k">Consortia still open</div><h3>Join one of these projects as a partner</h3>'
              '<p>All these projects except DR-MBANK are still in preparation. Tell us what your organisation brings and we will work with you, hand in hand, to bring you into the consortium.</p></div>'
              '<span class="go">Talk to us about joining →</span></a>')
    return f"""<section class="pj" id="projects" aria-labelledby="pj-h"><div class="wrap">
<div class="pj-head"><div><p class="kicker" style="color:var(--gold2)">European R&amp;D projects · ITEA · Eureka</p><h2 id="pj-h">Our participation in European projects</h2>
<p class="sub">{escape(C.PROJECTS_INTRO)}</p></div><ul class="pj-stats">{stats}</ul></div>
<article class="pj-feat"><div class="main"><span class="role">{escape(f["role"])}</span> {status_tag(f)}<span class="prog">{escape(f["programme"])}</span>
<h3>{title_link(f)}<span>{escape(f["title"])}</span></h3><p>{escape(f["pitch"])}</p>
<div class="what"><b>What Ullswater does</b>{escape(f["contribution"])}</div>
<div class="actions" style="margin-top:6px">{feat_btn}<a class="btn ghost" href="/projects/">All our projects</a></div></div>
<div class="side">{video_button(f, "pv pv-feat")}<ul>{side}</ul></div></article>
<div class="grid g3">{cards}</div>
<p class="pj-note">Programmes: ITEA 4 (Eureka Cluster on software innovation) and Eureka bilateral calls. {escape(C.PROJECTS_OPEN_NOTE)}</p>
</div></section>"""


def projects_ld():
    return {"@context": "https://schema.org", "@type": "ItemList", "name": "European R&D projects with Ullswater Investments",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
                "@type": "ResearchProject", "name": f"{p['acronym']} · {p['title']}", "alternateName": p["acronym"], "description": p["pitch"],
                "url": project_url(p) if p.get("live") else f"{BASE}/projects/#{p['slug']}",
                **({} if p.get("url") else {"funder": [{"@type": "Organization", "name": x.strip()} for x in p["programme"].split("·")[:2]]}),
                "member": {"@id": BASE + "/#org"}}} for i, p in enumerate(C.PROJECTS)]}


PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'


def video_iso(mmss):
    m, s = mmss.split(":")
    return f"PT{int(m)}M{int(s)}S"


def es_presentation(slug):
    """Spanish animated presentation of a project, if its files are in content/presentaciones/<slug>/."""
    if slug in C.PROJECT_VIDEOS_ES and (ROOT / "content" / "presentaciones" / slug / "index.html").exists():
        return f"/presentaciones/{slug}/?embed=1&auto=1", C.PROJECT_VIDEOS_ES[slug]
    v = C.PROJECT_VIDEOS.get(slug) or {}
    return (v["es"], v["len_es"]) if v.get("es") else (None, None)


def video_button(p, cls="pv"):
    """Click-to-play thumbnail: only our own image loads; YouTube (youtube-nocookie), the mp4 or the animated
    presentation (iframe) loads on click. The Spanish twin swaps in the Spanish presentation (data-es-*, see i18n.py)."""
    v = C.PROJECT_VIDEOS.get(p["slug"])
    if not v:
        return ""
    if v.get("yt"):
        src = f'data-yt="{v["yt"]}"'
    elif v.get("src"):
        src = f'data-src="{escape(v["src"])}"'
    else:
        src = f'data-mp4="{escape(v["mp4"])}"'
    es, es_len = es_presentation(p["slug"])
    if es and es.split("?")[0].endswith(".mp4"):
        es_attr = f' data-es-drop="data-yt data-src" data-es-data-mp4="{escape(es)}"'
    else:
        es_attr = (f' data-es-drop="data-yt data-mp4" data-es-data-src="{escape(es)}"' if es else "")
    thumb = f'/assets/img/projects/{p["slug"]}.jpg'
    es_thumb = f'/assets/img/projects/{p["slug"]}-es.jpg'
    es_img = f' data-es-src="{es_thumb}"' if es and (ROOT / "content" / "img" / "projects" / f'{p["slug"]}-es.jpg').exists() else ""
    es_dur = f' data-es-text="{es_len}"' if es else ""
    return (f'<button type="button" class="{cls}" {src}{es_attr} aria-label="Play the {escape(p["acronym"])} project video">'
            f'<img src="{thumb}"{es_img} alt="{escape(p["acronym"])} project video" width="960" height="540" loading="lazy">'
            f'<span class="play">{PLAY_SVG}</span><span class="dur" aria-hidden="true"{es_dur}>{v["len"]}</span></button>')


def project_video(p):
    v = C.PROJECT_VIDEOS.get(p["slug"])
    if not v:
        return ""
    link = (f'<a href="https://www.youtube.com/watch?v={v["yt"]}" target="_blank" rel="noopener">Watch on YouTube ↗</a>' if v.get("yt") else "")
    mins = int(v["len"].split(":")[0]) + 1
    es, es_len = es_presentation(p["slug"])
    es_line = (f' data-es-text="Español · {es_len} · ' + ("vídeo con locución generada con IA." if es.split("?")[0].endswith(".mp4") else "presentación animada con locución generada con IA.") + '"') if es else ""
    return (f'<div class="v">{video_button(p)}'
            f'<div class="vt"><b>Project video</b><p>' + (f'The challenge, the approach, the pilots and the consortium of {escape(p["acronym"])}, explained in under {mins} minutes.' if mins > 1
                                                    else f'{escape(p["acronym"])} in under a minute: an animated presentation with narration.') + '</p>'
            f'<p{es_line}>English · {v["len"]} · narration produced with an AI-generated voice.</p>{link}</div></div>')


def projects_videos_ld():
    out = []
    for p in C.PROJECTS:
        v = C.PROJECT_VIDEOS.get(p["slug"])
        if not v:
            continue
        d = {"@context": "https://schema.org", "@type": "VideoObject", "name": v["name"], "description": p["pitch"],
             "thumbnailUrl": f"{BASE}/assets/img/projects/{p['slug']}.jpg", "uploadDate": v["date"], "duration": video_iso(v["len"]),
             "inLanguage": "en", "publisher": {"@id": BASE + "/#org"}, "about": {"@type": "ResearchProject", "name": p["acronym"], "url": project_url(p)}}
        if v.get("src"):
            d["embedUrl"] = v["src"]
        elif v.get("yt"):
            d["embedUrl"] = f"https://www.youtube.com/embed/{v['yt']}"
            d["url"] = f"https://www.youtube.com/watch?v={v['yt']}"
        else:
            d["contentUrl"] = v["mp4"]
        out.append(d)
    return out


def projects_page(themes):
    chips = "".join(f'<button type="button" data-g="{g}" aria-pressed="{str(g == "all").lower()}">{escape(t)}</button>' for g, t in C.PROJECT_GROUPS)
    ways = "".join(f'<div class="card"><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for t, d in C.PROJECT_WAYS)
    rows = ""
    for p in C.PROJECTS:
        facts = "".join(f"<li><strong>{escape(v)}</strong> {escape(k)}</li>" for v, k in p["facts"])
        btn = (f'<a class="btn" href="{project_url(p)}" target="_blank" rel="noopener">Visit project site ↗</a>' if p.get("live")
               else '<span class="soon">Project site coming soon</span>')
        rows += (f'<article class="pj-row" id="{p["slug"]}" data-g="{p["group"]}"><div class="a"><div><div class="prog">{escape(p["programme"])}</div>'
                 f'<h2>{title_link(p)}</h2><div class="ch">{escape(p["challenge"])}</div></div>'
                 f'{status_tag(p, long=True)}</div>'
                 f'<div class="b"><div class="t">{escape(p["title"])}</div><p>{escape(p["pitch"])}</p><ul>{facts}</ul></div>'
                 f'<div class="c"><div><b>Our role</b><div class="r">{escape(p["role"])}</div><p>{escape(p["contribution"])}</p></div>{btn}</div>{project_video(p)}</article>')
    n = len(C.PROJECTS)
    st = "".join(f"<li><strong>{a}</strong>{escape(b)}</li>" for a, b in C.PROJECTS_STATS)
    body = hero("European R&amp;D projects · ITEA · Eureka", "Our participation in European projects",
                "From project leader to funding advisor: the European R&amp;D consortia that Ullswater Investments and its technology company, Software in a Box, are preparing today. Their consortia are still open to new partners, except DR-MBANK, which is already in execution.",
                crumbs("Projects"), extra=f'<ul class="stats">{st}</ul>') + f"""
<section class="band alt" style="padding:52px 0"><div class="wrap"><h2 style="font-size:24px">How we take part</h2><div class="grid g3">{ways}</div></div></section>
<section class="band"><div class="wrap"><div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between">
<p id="pj-count" style="margin:0;font-size:24px;font-weight:700;color:var(--navy)" aria-live="polite">{n} projects</p><div class="chips" role="group" aria-label="Filter by our role">{chips}</div></div>
{rows}
<p class="pj-note">Updated {fmt(date.today().isoformat())} · Source: draft proposals and consortium documents. {escape(C.PROJECTS_OPEN_NOTE)} Content does not necessarily reflect the views of the funding bodies.</p></div></section>
{cta("Want to join one of these consortia?", "These projects are still in preparation and open to new partners (except DR-MBANK). Tell us what you bring and we will work with you to bring you in.", "Schedule a meeting")}"""
    return page("/projects/", "Our participation in European projects | Ullswater Investments",
                "European R&D projects where Ullswater Investments takes part as project leader, national coordinator, partner or funding advisor: ITEA and Eureka.",
                body, themes, "projects", [projects_ld()] + projects_videos_ld())


FOOTER = f"""<footer class="site"><div class="wrap"><div class="cols">
<div><img class="flogo" src="/assets/logo.svg" alt="Ullswater Investments" width="200" height="26" loading="lazy"><p style="margin:0 0 10px">European funding advisors in Madrid and Brussels. Grants, loans and equity for innovation.</p>
<p style="margin:0 0 8px"><b style="color:#fff">Madrid</b> · Calle Ramírez de Arellano 17, 28043 Madrid, Spain</p><p style="margin:0 0 8px"><b style="color:#fff">Brussels</b> · Square de Meeûs 37, 1000 Brussels, Belgium</p><p style="margin:0"><a href="mailto:{C.EMAIL}" style="display:inline">{C.EMAIL}</a></p></div>
<div><h2>Services</h2><a href="/investment-readiness/">Investment Readiness</a><a href="/eu-fund-matching/">EU Fund Matching</a><a href="/strategic-positioning/">Strategic Positioning</a><a href="/tender-readiness/">Tender Readiness</a><a href="/courses/">Executive courses</a></div>
<div><h2>Projects</h2>{"".join(f'<a href="{project_url(p)}"' + (' target="_blank" rel="noopener"' if p.get("url") else "") + f'>{escape(p["acronym"])}</a>' for p in C.PROJECTS if p.get("in_footer", True))}<a href="/projects/"><b>All projects →</b></a></div>
<div><h2>Free tools</h2><a href="{C.CALLS}/">Open EU calls</a><a href="{C.CALLS}/finder/">Fund Finder</a><a href="{C.CALLS}/review/">AI pre-check</a><a href="{C.CALLS}/partners/">Partner board</a><a href="{C.CALLS}/alerts/">Email alerts</a><a href="{C.TENDERS}/">EU public tenders</a><a href="{C.TENDERS}/spain/" data-es-href="{C.TENDERS}/es/espana/" data-no-it>Public tenders in Spain</a><a href="/es/ayudas/" data-no-it>Grants in Spain (ES)</a><!--IT-FOOT--></div>
<div><h2>Insights</h2><a href="{C.NEWS}/">EU Funding News</a><a href="{C.EVENTS}/">EU Funding Events</a><a href="/guides/">EU funding guides</a><a href="/about/">About us</a><a href="{LINKEDIN}" target="_blank" rel="noopener me">LinkedIn ↗</a><a href="{YOUTUBE}" target="_blank" rel="noopener me">YouTube ↗</a></div>
</div><div class="legal"><span>© {date.today().year} Ullswater Investments S.L. · CIF B10740942</span><span><a href="/privacy/">Privacy</a><a href="/legal/">Legal notice</a><a href="/accessibility/">Accessibility</a><a href="/sitemap.xml">Sitemap</a></span></div></div></footer>"""


# Default language (shared by www, news, events and the project landings): visitor's EN/ES choice first,
# then country (Spain + Spanish-speaking Latin America -> Spanish, rest -> English). Source: scripts/ulang.js.
def _ulang():
    js = (ROOT / "scripts" / "ulang.js").read_text(encoding="utf-8")
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    js = "\n".join(l.strip() for l in js.splitlines() if l.strip())
    return "<style>html.ulang-wait body{visibility:hidden}</style><script>" + js + "</script>"
ULANG = _ulang()


# "Asistente de ayudas" chat (Worker ullswater-ai, code in the ullswater-calls repo: worker/widget.src.js). Same script on every site of the network.
CHAT_WIDGET = '<script src="https://api.ullswaterinvestments.com/widget.js" defer data-site="www"></script>'


# SEO audit Dec 2026, S-01: titles and descriptions that fit by design, never cut with «…» in the middle of a phrase
_STOP = set("""a al and as at by con da das de del della delle dei degli di do dos e el em en for from in la las le lo los na nas no nos o of on or
os para per pela pelo por sul sulla the to un una uno y""".split())


def _tidy(t):
    """Drop dangling words and punctuation at the end of a shortened phrase («… ayudas para la» → «… ayudas»)."""
    words = t.rstrip(" ,;:·|–-—(/").split(" ")
    while len(words) > 1 and (words[-1].lower().strip(",.;:") in _STOP or words[-1] in ("–", "-", "·", "|", "(", "—")):
        words.pop()
    t = " ".join(words).rstrip(" ,;:·|–-—(/")
    return t + ")" if t.count("(") > t.count(")") else t


def fit_title(text, limit=65):
    """Longest version of the title that fits, built from its own parts: first the brand and other trailing « | » parts go,
    then parenthetical asides, then the trailing parts after « · », « – », «: » or «, »; only as a last resort the phrase is
    shortened at a word boundary. No ellipsis."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    parts = text.split(" | ")
    while len(parts) > 1 and len(" | ".join(parts)) > limit:
        parts.pop()
    t = " | ".join(parts)
    if len(t) <= limit:
        return t
    t2 = re.sub(r"\s*\([^()0-9]*\)", "", t).strip()  # asides go; codes and years in brackets stay
    if t2 and len(t2) <= limit:
        return t2
    t = t2 or t
    word_cut = _tidy(t[:limit + 1].rsplit(" ", 1)[0])
    for sep in (" · ", " – ", " — ", " - ", ": ", ", "):
        segs = t.split(sep)
        while len(segs) > 1 and len(sep.join(segs)) > limit:
            segs.pop()
        # whole parts read better, but not at the price of most of the title (similar calls would end up with the same one)
        if len(sep.join(segs)) <= limit and len(sep.join(segs)) >= len(word_cut) * 0.8:
            return _tidy(sep.join(segs))
    return word_cut


def fit_desc(text, limit=160):
    """Whole sentences that fit; otherwise the clauses up to the last comma or semicolon that fits, closed with a full stop;
    only as a last resort a cut at a word boundary. No ellipsis. Abbreviations («L.r. 25», «n. 4», «Int. 3.4.1») are not
    taken as the end of a sentence."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    sents = re.split(r"(?<=[a-zà-ÿ)»\"]{3}[.!?])\s+(?=[A-ZÁÉÍÓÚÀÈÌÒÙÂÊÔÃÕÇÑ¿¡«\"])", text)
    out = ""
    for x in sents:
        if len(out + (" " if out else "") + x) > limit:
            break
        out += (" " if out else "") + x
    first = text[:limit - 1]

    def clause(minimum):
        for sep in ("; ", ", ", " – ", ": "):
            i = first.rfind(sep)
            if i >= minimum:
                return _tidy(first[:i]) + "."
        return ""
    for minimum in (100, 60):
        if len(out) >= minimum:
            return out
        c = clause(minimum)
        if c:
            return c
    return _tidy(first.rsplit(" ", 1)[0]) + "."


def _cut(text, limit):
    """Fit a title (limit up to 100) or a description to `limit` characters without cutting a phrase with «…»."""
    return fit_desc(text, limit) if limit > 100 else fit_title(text, limit)


def trim_meta(site):
    """Audit items 71 and 72: <title> of at most 65 characters (brand dropped first) and meta description of at most 160.
    Only the tags Google reads change; the h1 and the page text stay complete."""
    n = 0
    for f in site.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        o = s
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if m and len(_html.unescape(m.group(1))) > 65:
            t = _html.unescape(m.group(1))
            t = re.sub(r"\s*\|\s*Ullswater Investments$", "", t)
            s = s.replace(m.group(0), "<title>" + escape(_cut(t, 65)) + "</title>", 1)
        m = re.search(r'<meta\b[^>]*\bname="description"[^>]*>', s)  # the translated pages write the attributes in another order
        c = re.search(r'\bcontent="([^"]*)"', m.group(0)) if m else None
        if c and len(_html.unescape(c.group(1))) > 160:
            s = s.replace(m.group(0), '<meta name="description" content="' + escape(_cut(_html.unescape(c.group(1)), 160)) + '">', 1)
        if s != o:
            f.write_text(s, encoding="utf-8")
            n += 1
    return n


def _page_code(rel):
    """Short, stable code for a page taken from its address: the BDNS code, the Incentivi id or the Portugal 2030 notice."""
    m = re.search(r"/convocatoria/(\d+)/", rel)
    if m:
        return "BDNS " + m.group(1)
    m = re.search(r"/incentivo/(\d+)-", rel)
    if m:
        return "n. " + m.group(1)
    m = re.search(r"/aviso/([a-z0-9-]+)/", rel)
    if m:
        return m.group(1).upper()
    return ""


def unique_titles(site):
    """Audit items 55 and 97 on www: no two indexable pages of the same language share a <title>. Calls with the same
    official name (lots, provinces, yearly editions) get their own code at the end, still within 65 characters."""
    seen = {}
    for f in site.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        head = s[:6000]
        if 'http-equiv="refresh"' in head or re.search(r'<meta name="robots" content="[^"]*noindex', head):
            continue
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        lang = re.search(r'<html[^>]*\blang="([a-z]{2})', s)
        if m:
            seen.setdefault((lang.group(1) if lang else "", m.group(1)), []).append(f)
    n = 0
    for (lang, title), files in seen.items():
        if len(files) < 2:
            continue
        base = re.sub(r"\s*\|\s*Ullswater Investments$", "", _html.unescape(title)).rstrip("… ")
        for f in files:
            code = _page_code("/" + f.relative_to(site).as_posix())
            if not code:
                continue
            new = _cut(base, 65 - len(code) - 3) + " · " + code
            s = f.read_text(encoding="utf-8")
            s = s.replace(f"<title>{title}</title>", "<title>" + escape(new) + "</title>", 1)
            f.write_text(s, encoding="utf-8")
            n += 1
    return n


BOOK_NOTE = {"es": "Se abre la agenda de Outlook en otra pestaña", "it": "Si apre l'agenda di Outlook in un'altra scheda",
             "pt": "Abre a agenda do Outlook noutro separador", "en": "Opens our Outlook booking page in a new tab"}


def add_rum(site):
    """Audit S-14: real-user Core Web Vitals on every page (/assets/rum.js = web-vitals + scripts/rum.js, sent to the
    ullswater-ai Worker). Redirect stubs and pages without a body are left alone."""
    js = (ROOT / "content" / "vendor" / "web-vitals.iife.js").read_text(encoding="utf-8") + "\n" + \
        (ROOT / "scripts" / "rum.js").read_text(encoding="utf-8")
    (site / "assets" / "rum.js").write_text(js, encoding="utf-8")
    tag = f'<script src="/assets/rum.js?v={VER}" defer></script>'
    n = 0
    for f in site.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        if "/assets/rum.js" in s or "</body>" not in s or 'http-equiv="refresh"' in s:
            continue
        f.write_text(s.replace("</body>", tag + "</body>", 1), encoding="utf-8")
        n += 1
    return n


def mark_booking_links(site):
    """Audit item 19: every link to the Outlook booking page says, before the click, that it opens in another tab
    (↗ after the text and a title the screen readers and the mouse show)."""
    n = 0
    href = 'href="' + escape(C.BOOK) + '"'
    for f in site.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        if href not in s and C.BOOK not in s:
            continue
        m = re.search(r'<html[^>]*\blang="([a-z]{2})', s)
        note = escape(BOOK_NOTE.get(m.group(1) if m else "en", BOOK_NOTE["en"]))

        def fix(a):
            tag, text = a.group(1), a.group(2)
            if "title=" not in tag:
                tag = tag[:-1] + f' title="{note}">'
            if not text.rstrip().endswith("↗"):
                text = text.rstrip() + " ↗"
            return tag + text + "</a>"
        o = s
        s = re.sub(r'(<a\b[^>]*href="' + re.escape(C.BOOK) + r'"[^>]*>)(.*?)</a>', fix, s, flags=re.S)
        if s != o:
            f.write_text(s, encoding="utf-8")
            n += 1
    return n


NOT_FOUND = "/not-found/"


def page(path, title, desc, body, themes, current="", jsonld=None, bilingual=True):
    canon = BASE + path
    it_alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}{path}">' for l, on in INTL_LIVE.items() if on)
    alt = (f'<link rel="alternate" hreflang="en" href="{BASE}{path}"><link rel="alternate" hreflang="es" href="{BASE}/es{path}">{it_alt}<link rel="alternate" hreflang="x-default" href="{BASE}{path}">'
           if bilingual else "")
    it_link = "".join(f'<a href="/{l}{path}" hreflang="{l}" lang="{l}" data-lang="{l}">{l.upper()}</a>' for l, on in INTL_LIVE.items() if on)
    switch = (f'<nav class="lang" aria-label="Language"><a href="{path}" hreflang="en" lang="en" data-lang="en" aria-current="true">EN</a>'
              f'<a href="/es{path}" hreflang="es" lang="es" data-lang="es">ES</a>{it_link}</nav>' if bilingual else "")
    # S-12: the full organisation entity only on the home and about pages; elsewhere a reference to it by @id
    lds = [ORG if path in ("/", "/about/") else ORG_REF] + ([WEBSITE] if path == "/" else []) + (jsonld if isinstance(jsonld, list) else [jsonld] if jsonld else [])
    bc = breadcrumb_ld(path, title)
    if bc and not any(isinstance(x, dict) and x.get("@type") == "BreadcrumbList" for x in lds):
        lds.append(bc)
    robots = '<meta name="robots" content="noindex,nofollow">' if STAGING else '<meta name="robots" content="index,follow,max-image-preview:large">'
    banner = '<div class="staging">Review copy of the new www.ullswaterinvestments.com, not yet live.</div>' if STAGING else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">{'' if path == '/404.html' else f'<link rel="canonical" href="{canon}">'}{alt}{ULANG}{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="Ullswater Investments · EU Funding Advisors"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canon}"><meta property="og:locale" content="en_GB"><meta property="og:image" content="{BASE}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Ullswater Investments · EU Funding Advisors"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/assets/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="EU Funding News" href="{C.NEWS}/feed.xml">
<link rel="preload" href="/assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={VER}"><script type="application/ld+json">{json.dumps(lds if len(lds) > 1 else lds[0], ensure_ascii=False)}</script></head><body>
<a class="skip" href="#main">Skip to content</a>{banner}{header(themes, current).replace('<button class="burger"', switch + '<button class="burger"')}<main id="main">{body}</main>{FOOTER.replace("<!--IT-FOOT-->", (f'<a href="{C.TENDERS}/it/italia/" data-only-it>Public tenders in Italy</a>' if IT_TENDERS else "") + f'<a href="{pt_tenders()}" data-only-pt>Public tenders in Portugal</a><a href="/#interreg-es-pt" data-only-pt>Interreg Spain-Portugal</a>')}<script src="/assets/site.js?v={VER}" defer></script>{CHAT_WIDGET}</body></html>"""


NF_TEXT = {  # audit Dec 2026, item 17: one 404.html serves every path; it speaks the language of the address
    "es": ("Página no encontrada", "La página que buscas ha cambiado de sitio o ya no existe.", "Inicio", "Convocatorias de la UE abiertas"),
    "it": ("Pagina non trovata", "La pagina che cerchi è stata spostata o non esiste più.", "Home", "Bandi UE aperti"),
    "pt": ("Página não encontrada", "A página que procura mudou de lugar ou já não existe.", "Início", "Concursos da UE abertos"),
}


def localize_404():
    """Add the Spanish, Italian and Portuguese header, footer and texts to 404.html; a small script shows them for /es/, /it/ and /pt/ addresses."""
    f = SITE / "404.html"
    html = f.read_text(encoding="utf-8")
    tpl, data = "", {}
    for lang, (h1, lead, home, calls) in NF_TEXT.items():
        src = SITE / lang / "index.html"
        if not src.exists():
            continue
        other = src.read_text(encoding="utf-8")
        hm = re.search(r'<header class="site">.*?</header>', other, re.S)
        fm = re.search(r'<footer class="site">.*?</footer>', other, re.S)
        if not (hm and fm):
            continue
        tpl += f'<template id="nf-h-{lang}">{hm.group(0)}</template><template id="nf-f-{lang}">{fm.group(0)}</template>'
        data[lang] = {"t": h1, "l": lead, "h": home, "c": calls, "u": f"/{lang}/"}
    js = ("<script>(function(){var D=" + json.dumps(data, ensure_ascii=False) + ",m=location.pathname.match(/^\\/(es|it|pt)(\\/|$)/),l=m&&m[1],d=l&&D[l];if(!d)return;"
          "document.documentElement.lang=l;document.title=d.t+' | Ullswater Investments';"
          "function sw(sel,id){var a=document.querySelector(sel),t=document.getElementById(id);if(a&&t)a.outerHTML=t.innerHTML}"
          "sw('header.site','nf-h-'+l);sw('footer.site','nf-f-'+l);var h=document.querySelector('.hero');if(!h)return;"
          "h.querySelector('h1').textContent=d.t;h.querySelector('.lead').textContent=d.l;var b=h.querySelectorAll('.actions a');"
          "if(b[0]){b[0].textContent=d.h;b[0].href=d.u}if(b[1])b[1].textContent=d.c;})();</script>")
    html = html.replace('<script src="/assets/site.js', tpl + js + '<script src="/assets/site.js', 1)
    f.write_text(html, encoding="utf-8")


def hero(kicker, h1, lead, crumbs="", small=True, actions="", extra=""):
    return f"""<section class="hero{' sm' if small else ''}"><div class="wrap">{crumbs}<p class="kicker">{kicker}</p><h1>{h1}</h1><p class="lead">{lead}</p>{f'<div class="actions">{actions}</div>' if actions else ''}{extra}</div></section>"""


def crumbs(name):
    return f'<div class="crumbs"><a href="/">Home</a> › {escape(name)}</div>'


def cta(title="Ready to discuss your European strategy?", text="Let's find the right funding opportunity for your project.", label="Book a meeting"):
    return f"""<section class="band"><div class="wrap"><div class="cta"><div><h2>{title}</h2><p>{text}</p></div>
<div class="actions" style="margin:0"><a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">{label}</a><a class="btn ghost" href="mailto:{C.EMAIL}">Email us</a></div></div></div></section>"""


def offices_band(alt=False):
    cards = ""
    for o in C.OFFICES:
        cards += (f'<article class="office"><figure><img src="{o["img"]}" alt="{escape(o["alt"])}" width="1000" height="625" loading="lazy"><figcaption>{escape(o["credit"])}</figcaption></figure>'
                  f'<div class="ob"><span class="tag">{escape(o["role"])}</span><h3>{escape(o["city"])}</h3>'
                  f'<address>{escape(o["street"])}<br>{escape(o["postcode"])} {escape(o["locality"])}, {escape(o["country"])}</address>'
                  f'<p>{escape(o["note"])}</p><a class="go" href="{o["map"]}" target="_blank" rel="noopener">Get directions ↗</a></div></article>')
    return f"""<section class="band{' alt' if alt else ''}" id="offices"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Our offices</p><h2>Madrid and Brussels</h2>
<p class="sub">From our headquarters in Madrid and our office in the heart of the European Quarter in Brussels, we work alongside the European institutions and our clients across Europe.</p>
<div class="grid g2">{cards}</div><p style="margin-top:18px;color:var(--muted);font-size:15px">Visits by appointment: <a href="{C.BOOK}" target="_blank" rel="noopener">book a meeting</a> or write to <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>.</p></div></section>"""


def tools_band():
    cards = "".join(f'<a class="card" href="{u}"><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="go">Open →</span></a>' for t, d, u in C.TOOLS)
    return f"""<section class="band alt"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Free tools</p><h2>Find, test and team up for EU calls</h2>
<p class="sub">Our public tools are built on live data from the European Commission's Funding &amp; Tenders Portal, CORDIS and the Spanish BDNS.</p><div class="grid g3">{cards}</div></div></section>"""


def ayudas_band(ay):
    """Promotion of /es/ayudas/ (grants for companies in Spain) right under the home hero."""
    if not ay or not ay.get("open"):
        return ""
    pills = "".join(f'<a href="/es/ayudas/{ayudas.slug(r)}/">{escape(r)}<span>{n:,}</span></a>' for r, n in ay["regions"])
    return f"""<section class="band ay-promo" id="grants-spain" data-no-it><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Grants for companies in Spain</p>
<h2>Every open State and regional grant for companies in Spain, in one place</h2>
<p class="sub">Every morning we check the Base de Datos Nacional de Subvenciones (BDNS) and publish the grants open to SMEs and large companies, with deadline, budget, beneficiaries and a direct link to apply. Free and in Spanish.</p>
<div class="actions"><a class="btn" href="/es/ayudas/">See the {ay["open"]:,} open grants →</a><a class="btn line" href="/es/ayudas/estatales/">State grants</a></div></div>
<ul class="ayp-stats"><li><strong>{ay["open"]:,}</strong>grants open today</li><li><strong>{ay["state"]:,}</strong>State calls</li><li><strong>{ay["regional"]:,}</strong>regional calls</li><li class="hl"><strong>{ay["closing7"]}</strong>closing in the next 7 days</li></ul></div>
<nav class="ayp-regions" aria-label="Grants by region">{pills}</nav>
<p class="ayp-src">Source: BDNS (IGAE, Ministry of Finance) · updated {date.fromisoformat(ay["updated"][:10]):%d/%m/%Y}</p></div></section>"""


def tenders_band(tn):
    """Promotion of tenders.ullswaterinvestments.com (public tenders in Europe) under the home hero, same layout as the grants band."""
    if not tn or not tn.get("total"):
        return ""
    cc = tn.get("countries") or {}
    names = {"ESP": ("Spain", "es"), "FRA": ("France", "fr"), "DEU": ("Germany", "de"), "ITA": ("Italy", "it"), "POL": ("Poland", "pl"), "PRT": ("Portugal", "pt"),
             "BEL": ("Belgium", "be"), "NLD": ("Netherlands", "nl"), "AUT": ("Austria", "at"), "SWE": ("Sweden", "se"), "CZE": ("Czechia", "cz"), "ROU": ("Romania", "ro"),
             "DNK": ("Denmark", "dk"), "FIN": ("Finland", "fi"), "IRL": ("Ireland", "ie"), "GRC": ("Greece", "gr"), "HUN": ("Hungary", "hu"), "NOR": ("Norway", "no")}
    pills = f'<a href="{C.TENDERS}/country/eu/" data-es-href="{C.TENDERS}/es/pais/eu/">EU institutions<span>{tn.get("eu", 0):,}</span></a>' + "".join(
        f'<a href="{C.TENDERS}/country/{names[k][1]}/" data-es-href="{C.TENDERS}/es/pais/{names[k][1]}/">{names[k][0]}<span>{n:,}</span></a>'
        for k, n in sorted(cc.items(), key=lambda kv: -kv[1]) if k in names)
    soon = tn.get("closingIn7Days")
    soon_li = (f'<li class="hl"><strong>{soon:,}</strong>closing in the next 7 days</li>' if soon is not None
               else f'<li class="hl"><strong>{tn.get("closingIn30Days", 0):,}</strong>closing in the next 30 days</li>')
    upd = str(tn.get("updated") or "")[:10]
    upd_s = f" · updated {date.fromisoformat(upd):%d/%m/%Y}" if upd else ""
    return f"""<section class="band ay-promo tn-promo" id="public-tenders"><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Public tenders in Europe</p>
<h2>Every open public tender in Europe, in one place</h2>
<p class="sub">Every day we collect the calls for tenders of the EU institutions and agencies and the national, regional and local tenders of every European country published in TED, with deadline, buyer, sector (CPV), estimated value and the official notice. Ask our AI assistant or search by country and sector.</p>
<div class="actions"><a class="btn" href="{C.TENDERS}/" data-es-href="{C.TENDERS}/es/">See the {tn["total"]:,} open tenders →</a><a class="btn line" href="{C.TENDERS}/country/es/" data-es-href="{C.TENDERS}/es/pais/es/" data-it-href="{C.TENDERS}/country/it/" data-it-text="Gare d'appalto in Italia" data-pt-href="{pt_tenders()}" data-pt-text="Concursos públicos em Portugal">Tenders in Spain</a></div></div>
<ul class="ayp-stats"><li><strong>{tn["total"]:,}</strong>tenders open today</li><li><strong>{tn.get("eu", 0):,}</strong>of the EU institutions</li><li data-no-it><strong>{cc.get("ESP", 0):,}</strong>in Spain</li>{soon_li}</ul></div>
<nav class="ayp-regions" aria-label="Tenders by country">{pills}</nav>
<p class="ayp-src">Source: EU Funding &amp; Tenders Portal and TED (Publications Office of the EU){upd_s}</p></div></section>"""


TN_REGION_EN = {"Andalucía": "Andalusia", "Aragón": "Aragon", "Canarias": "Canary Islands", "Castilla y León": "Castile and León",
                "Castilla-La Mancha": "Castile-La Mancha", "Cataluña": "Catalonia", "Comunidad de Madrid": "Madrid", "Comunitat Valenciana": "Valencian Community",
                "Illes Balears": "Balearic Islands", "Navarra": "Navarre", "País Vasco": "Basque Country", "Región de Murcia": "Murcia"}


def italy_grants_band(ag):
    """Italian site only (data-only-it): promotion of /it/agevolazioni/ (open incentives of the national catalogue Incentivi Italia)."""
    if not ag or not ag.get("open"):
        return ""
    return f"""<section class="band ay-promo" id="grants-italy" data-only-it><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Grants for companies in Italy</p>
<h2>Every open incentive for companies in Italy, in one place</h2>
<p class="sub">We read the national catalogue of incentives «Incentivi Italia» (Ministry of Enterprises and Made in Italy), with the measures of the State, the regions, the autonomous provinces and the chambers of commerce, and publish the open ones with deadline, budget, form of support and the official factsheet, region by region.</p>
<div class="actions"><a class="btn" href="/it/agevolazioni/">See the {ag["open"]:,} open incentives →</a><a class="btn line" href="/it/agevolazioni/lombardia/">Incentives in Lombardy</a></div></div>
<ul class="ayp-stats"><li><strong>{ag["open"]:,}</strong>incentives open today</li><li><strong>{ag["companies"]:,}</strong>for companies</li><li><strong>{ag["grants"]:,}</strong>non-repayable grants</li><li class="hl"><strong>{ag["closing30"]}</strong>closing in the next 30 days</li></ul></div>
<p class="ayp-src">Source: Incentivi Italia, Ministry of Enterprises and Made in Italy (incentivi.gov.it) · updated {date.fromisoformat(ag["updated"][:10]):%d/%m/%Y}</p></div></section>"""


def italy_tenders_band(ti):
    """Italian site only (data-only-it): promotion of tenders./italy/ (public tenders in Italy from ANAC), same layout as the Spanish band."""
    if not ti or not ti.get("total"):
        return ""
    lv = ti.get("levels") or {}
    local = sum(lv.get(k, 0) for k in ("diputacion", "comarca", "ayuntamiento"))
    upd = str(ti.get("updated") or "")[:10]
    upd_s = f" · updated {date.fromisoformat(upd):%d/%m/%Y}" if upd else ""
    return f"""<section class="band ay-promo" id="tenders-italy" data-only-it><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Public tenders in Italy</p>
<h2>Every open public tender in Italy, from the State to your municipality</h2>
<p class="sub">Every day we read the national database of public contracts of ANAC (Pubblicità Legale) and publish every tender open for bids by level of government: State, regions and regional health authorities, provinces, unions of municipalities and municipalities, with a dedicated page for IT, software and digital tenders.</p>
<div class="actions"><a class="btn" href="{C.TENDERS}/it/italia/">See the {ti["total"]:,} open tenders →</a><a class="btn line" href="{C.TENDERS}/it/italia/informatica/">IT and digital tenders</a></div></div>
<ul class="ayp-stats"><li><strong>{ti["total"]:,}</strong>tenders open today</li><li><strong>{lv.get("nacional", 0):,}</strong>of the State</li><li><strong>{lv.get("autonomico", 0):,}</strong>of the regions</li><li><strong>{local:,}</strong>of local authorities</li><li class="hl"><strong>{ti.get("ti", 0):,}</strong>IT, software and digital</li></ul></div>
<p class="ayp-src">Source: ANAC, Banca dati nazionale dei contratti pubblici (Pubblicità Legale){upd_s}</p></div></section>"""


def pt_grants_band(ap):
    """Portuguese site only (data-only-pt): promotion of /pt/apoios/ (open notices of Portugal 2030), same layout as the Spanish grants band."""
    if not ap or not ap.get("open"):
        return ""
    return f"""<section class="band ay-promo" id="grants-portugal" data-only-pt><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Grants in Portugal</p>
<h2>Every open Portugal 2030 notice, in one place</h2>
<p class="sub">Every day we read the notices of Portugal 2030 (COMPETE, Sustainable, People, the regional programmes and Mar 2030) and publish the open ones with deadline, budget, funds and the official documents, marking those aimed at companies.</p>
<div class="actions"><a class="btn" href="/pt/apoios/">See the {ap["open"]:,} open notices →</a><a class="btn line" href="#interreg-es-pt">Interreg Spain-Portugal</a></div></div>
<ul class="ayp-stats"><li><strong>{ap["open"]:,}</strong>notices open today</li><li><strong>{ap["companies"]:,}</strong>for companies</li><li><strong>{ap["soon"]}</strong>opening soon</li><li class="hl"><strong>{ap["closing7"]}</strong>closing in the next 7 days</li></ul></div>
<p class="ayp-src">Source: Portugal 2030 (portugal2030.pt) · updated {date.fromisoformat(ap["updated"][:10]):%d/%m/%Y}</p></div></section>"""


PT_DISTRICT_EN = {"Lisboa": "Lisbon", "Açores": "Azores"}


def portugal_tenders_band(tp):
    """Portuguese site only (data-only-pt): promotion of tenders./pt/portugal/ (public tenders in Portugal from Portal BASE), same layout as the Italian band."""
    if not PT_TENDERS or not tp or not tp.get("total"):
        return ""
    lv = tp.get("levels") or {}
    local = sum(lv.get(k, 0) for k in ("diputacion", "comarca", "ayuntamiento"))
    pills = "".join(
        f'<a href="{pt_tenders(ayudas.slug(r) + "/")}">{escape(r)}<span>{n:,}</span></a>'
        for r, n in sorted((tp.get("regions") or {}).items(), key=lambda kv: ayudas.slug(kv[0])))
    upd = str(tp.get("updated") or "")[:10]
    upd_s = f" · updated {date.fromisoformat(upd):%d/%m/%Y}" if upd else ""
    return f"""<section class="band ay-promo" id="tenders-portugal" data-only-pt><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Public tenders in Portugal</p>
<h2>Every open public tender in Portugal, from the State to your parish</h2>
<p class="sub">Every day we read Portal BASE, where every Portuguese contracting authority publishes its procedure notices, and list every tender open for bids by level of government and district: State and national health service, Azores and Madeira, intermunicipal bodies, municipalities and parishes, with a dedicated page for IT, software and digital tenders.</p>
<div class="actions"><a class="btn" href="{pt_tenders()}">See the {tp["total"]:,} open tenders →</a><a class="btn line" href="{pt_tenders("informatica/")}">IT and digital tenders</a></div></div>
<ul class="ayp-stats"><li><strong>{tp["total"]:,}</strong>tenders open today</li><li><strong>{lv.get("nacional", 0):,}</strong>of the State</li><li><strong>{local:,}</strong>of local authorities</li><li><strong>{tp.get("closingIn7Days", 0):,}</strong>closing in the next 7 days</li><li class="hl"><strong>{tp.get("ti", 0):,}</strong>IT, software and digital</li></ul></div>
<nav class="ayp-regions" aria-label="Tenders by district">{pills}</nav>
<p class="ayp-src">Source: Portal BASE (IMPIC), procedure notices published in the Diário da República{upd_s}</p></div></section>"""


def interreg_pt_band(tn=None):
    """Portuguese site only (data-only-pt): Interreg Spain-Portugal (POCTEP), the most useful EU programme for Spanish-Portuguese
    projects (Emilio, 29 Nov 2026), plus the open tenders in Portugal from tenders. (TED)."""
    pt = ((tn or {}).get("countries") or {}).get("PRT", 0)
    pt_li = f'<li><strong>{pt:,}</strong>open tenders in Portugal (EU threshold)</li>' if pt else ""
    return f"""<section class="band ay-promo" id="interreg-es-pt" data-only-pt><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">Highlighted</span>Interreg Spain-Portugal (POCTEP) 2021-2027</p>
<h2>Cross-border projects between Portugal and Spain, funded by the EU</h2>
<p class="sub">Interreg Spain-Portugal (POCTEP) co-finances projects carried out jointly by Portuguese and Spanish companies, universities, technology centres and public bodies: innovation, competitiveness of SMEs, digitalisation, climate and environment, tourism and services in the border regions. We find the right call, build the consortium with partners on both sides of the border and write the proposal.</p>
<div class="actions"><a class="btn" href="{POCTEP}" target="_blank" rel="noopener">Calls and rules of POCTEP ↗</a><a class="btn line" href="{C.BOOK}" target="_blank" rel="noopener">Find partners with us</a></div></div>
<ul class="ayp-stats"><li><strong>2</strong>countries, one consortium</li><li><strong>1</strong>application for both sides of the border</li>{pt_li}<li class="hl"><strong>48 h</strong>for our first assessment of your idea</li></ul></div>
<p class="ayp-src">Also in Portugal: <a href="/pt/apoios/">open calls of Portugal 2030</a> · <a href="{pt_tenders()}">open public tenders in Portugal</a></p></div></section>"""


def spain_tenders_band(ts):
    """Promotion of tenders./spain/ (public tenders in Spain by level of government, from PLACSP), same layout as the grants band."""
    if not ts or not ts.get("total"):
        return ""
    lv = ts.get("levels") or {}
    local = sum(lv.get(k, 0) for k in ("diputacion", "comarca", "ayuntamiento"))
    pills = "".join(
        f'<a href="{C.TENDERS}/spain/{ayudas.slug(TN_REGION_EN.get(r, r))}/" data-es-href="{C.TENDERS}/es/espana/{ayudas.slug(r)}/">{escape(TN_REGION_EN.get(r, r))}<span>{n:,}</span></a>'
        for r, n in sorted((ts.get("regions") or {}).items(), key=lambda kv: TN_REGION_EN.get(kv[0], kv[0])))
    upd = str(ts.get("updated") or "")[:10]
    upd_s = f" · updated {date.fromisoformat(upd):%d/%m/%Y}" if upd else ""
    return f"""<section class="band ay-promo" id="tenders-spain" data-no-it><div class="wrap"><div class="ayp"><div>
<p class="kicker" style="color:var(--gold2)"><span class="ayp-new">New</span>Public tenders in Spain</p>
<h2>Every open public tender in Spain, from the State to your town council</h2>
<p class="sub">Every day we read the Public Sector Procurement Platform, with the regional platforms of Catalonia, the Basque Country, Madrid, Galicia, Andalusia and Navarre, and publish every tender open for bids by level of government: State, regional governments, provincial councils, county councils and town councils.</p>
<div class="actions"><a class="btn" href="{C.TENDERS}/spain/" data-es-href="{C.TENDERS}/es/espana/">See the {ts["total"]:,} open tenders →</a><a class="btn line" href="{C.TENDERS}/spain/municipal/" data-es-href="{C.TENDERS}/es/espana/ayuntamientos/">Town council tenders</a></div>
<p style="margin:16px 0 0;font-size:16px"><a href="{C.TENDERS}/es/espana/fichas/" style="color:var(--navy);font-weight:600;text-decoration:underline">Tenders read in full by Ullswater: factsheet, PDF and free «can you win it?» diagnosis →</a></p></div>
<ul class="ayp-stats"><li><strong>{ts["total"]:,}</strong>tenders open today</li><li><strong>{lv.get("nacional", 0):,}</strong>of the State</li><li><strong>{lv.get("autonomico", 0) + local:,}</strong>regional and local</li><li class="hl"><strong>{ts.get("closingIn7Days", 0):,}</strong>closing in the next 7 days</li></ul></div>
<nav class="ayp-regions" aria-label="Tenders by region">{pills}</nav>
<p class="ayp-src">Source: Plataforma de Contratación del Sector Público (Ministry of Finance){upd_s}</p></div></section>"""


SEND_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>'
SPARK_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M6 18l2-2M16 8l2-2"/></svg>'


def topic_chip(t):
    g, en, es, qen, qes, url, url_es, top = t
    ext = url.startswith("http") and "www.ullswaterinvestments.com" not in url
    es_href = f' data-es-href="{url_es}"' if url_es else ""
    no_it = " data-no-it" if ("Spain" in en + qen or "/es/ayudas/" in url or "/spain/" in url) else ""
    return (f'<a class="tchip" href="{url}"{es_href}{no_it} data-q="{escape(qen)}" data-es-data-q="{escape(qes)}"'
            f'{" target=\"_blank\" rel=\"noopener\"" if ext else ""}>{en}</a>')


def benchmark_chip():
    en, es, qen, qes = C.BENCHMARK_CHIP
    return (f'<a class="tchip bm" href="{C.BENCHMARK_URL}" data-q="{escape(qen)}" data-es-data-q="{escape(qes)}" '
            f'target="_blank" rel="noopener" data-no-it>{en}</a>')


def agenda_band(ag):
    """EU Agenda calendar (events.ullswaterinvestments.com/calendar/): first block of the home page, above the hero (Emilio, 25 Dec 2026, confirmed 2 Jan 2027)."""
    if not ag or not ag.get("total"):
        return ""
    cal = C.EVENTS + "/calendar/"
    today = date.today().isoformat()
    nxt = [x for x in ag["next"] if x["start"] >= today]
    li = "".join(f'<li><span class="d">{fmt(x["start"])}</span><span><a href="{escape(x["url"])}">{escape(x["title"])}</a><small>{escape(x["place"])}</small></span></li>' for x in nxt)
    ic = lambda d: f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'
    # Vertical carousel: every date is in the HTML; without JavaScript it is a plain scrolling list and the controls stay hidden
    ctl = f"""<div class="agc-ctl" hidden><button type="button" class="agc-up" aria-label="Previous date" title="Previous date">{ic("M6 15l6-6 6 6")}</button>
<div class="agc-bar" aria-hidden="true"><i class="agc-fill"></i><i class="agc-thumb"></i></div>
<button type="button" class="agc-down" aria-label="Next date" title="Next date">{ic("M6 9l6 6 6-6")}</button>
<button type="button" class="agc-pause" aria-label="Pause" title="Pause">{ic("M9 6v12M15 6v12")}</button><button type="button" class="agc-play" aria-label="Play" title="Play" hidden>{ic("M8 5.5v13l10.5-6.5z")}</button>
<span class="agc-n">1–3 / {len(nxt)}</span></div>""" if len(nxt) > 3 else ""
    return f"""<section class="agb" id="eu-agenda" aria-labelledby="agb-t"><div class="wrap"><div>
<p class="kicker"><span class="ayp-new">New</span>EU Agenda calendar</p>
<h2 id="agb-t">What is coming up in Europe: funding, rules and tenders</h2>
<p class="agb-s">{ag["total"]} upcoming dates in one calendar, {ag["tenders"]} of them related to public procurement.</p>
<div class="actions"><a class="btn" href="{cal}">Open the calendar →</a><a class="btn line" href="{cal}#tenders">Only tenders</a></div></div>
{f'<div class="agc"><ul class="list">{li}</ul>{ctl}</div>' if li else ''}</div></section>"""


def benchmark_band():
    """Announcement of the compliance benchmark (benchmark.ullswaterinvestments.com) right under the home hero."""
    en, es, qen, qes = C.BENCHMARK_CHIP
    return f"""<section class="band bm-promo" id="compliance-benchmark" data-no-it><div class="wrap"><div class="bmp"><div>
<p class="kicker"><span class="bm-new">New</span>Compliance benchmark · Spain 2027</p>
<h2>We are building the map of regulatory compliance solutions in Spain</h2>
<p class="sub">Ullswater Investments is preparing a benchmark of the organisations and solutions that help companies comply with the GDPR, the AI Act, NIS2, the ENS and the EU data rules. It is free and voluntary, with no ranking and no seals: every law firm, consultancy, auditor or technology company presents its solution with the same profile. The results will be published in February 2027 and sent to 50 media outlets.</p>
<div class="actions"><a class="btn bm" href="{C.BENCHMARK_URL}" target="_blank" rel="noopener">Go to the benchmark website ↗</a><a class="btn line" href="{C.BENCHMARK_URL}" data-q="{escape(qen)}" data-es-data-q="{escape(qes)}" target="_blank" rel="noopener">Ask our AI assistant</a></div></div>
<ul class="bmp-facts"><li><strong>19</strong>regulations in 6 categories</li><li><strong>Free</strong>no fee and no prices requested</li><li><strong>31 Jan 2027</strong>deadline to send your profile</li><li><strong>50</strong>media outlets will receive the report</li></ul></div></div></section>"""


def proof(where):
    """Trust line of the home hero (audit Dec 2026, items 3, 6 and 10): value proposition and the team's track record,
    from the same PROJECTS_STATS used on /projects/, so the figures cannot drift apart. Rendered twice: 'd' after the
    lead (desktop) and 'm' after the question box (mobile), so the box stays in the first screen on phones."""
    st = "".join(f"<li><strong>{n}</strong>{escape(t)}</li>" for n, t in C.PROJECTS_STATS[:2])
    return (f'<div class="proof {where}"><p class="why">{escape(C.VALUE_PROP)}</p>'
            f'<ul class="pstats">{st}<li><strong>2</strong>offices, in Madrid and Brussels</li></ul></div>')


def ai_hero(st, ay=None, soon30=None, tn=None):
    """Home hero as an AI entry point (ARGOS style, Ullswater colours): a large question box for the Funding Assistant
    and the 20 key topics of the site as chips. Chips are plain links for crawlers and visitors without JavaScript."""
    top = benchmark_chip() + "".join(topic_chip(t) for t in C.TOPICS if t[7])
    groups = ""
    for gid, gen, ges in C.TOPIC_GROUPS:
        chips = "".join(topic_chip(t) for t in C.TOPICS if t[0] == gid)
        groups += f'<div class="tgroup"><h2{" data-it-text=\"Trova il tuo finanziamento\" data-pt-text=\"Encontre o seu financiamento\"" if gid == "es" else ""}>{gen}</h2><div class="tlist">{chips}</div></div>'
    kpis = ""
    if st:
        # Each figure links to its own page on calls. (one URL per figure, so Cloudflare Web Analytics counts the clicks of each)
        tiles = [(st["open"], "EU calls open now", f"{C.CALLS}/open/", "See the calls →"),
                 (st["forthcoming"], "forthcoming calls", f"{C.CALLS}/forthcoming/", "See the calls →"),
                 (soon30 if soon30 is not None else st["closingIn30Days"], "closing in 30 days", f"{C.CALLS}/closing-soon/", "See the deadlines →"),
                 (st["programmes"], "EU programmes tracked", f"{C.CALLS}/programmes/", "See the programmes →")]
        if ay and ay.get("open"):
            tiles.append((ay["open"], "grants open in Spain (State and regional)", "/es/ayudas/", "See the grants (in Spanish) →"))
        if tn and tn.get("total"):
            tiles.append((tn["total"], f"public tenders open in Europe ({tn['eu']:,} of the EU institutions)", f"{C.TENDERS}/", "See the tenders →"))
        kpis = '<ul class="kpis">' + "".join(
            f'<li{" data-no-it" if u.startswith("/es/ayudas/") else ""}><a href="{u}" data-kpi="{i}"><strong>{n:,}</strong><span>{t}</span><span class="go">{g}</span></a></li>'
            for i, (n, t, u, g) in enumerate(tiles)) + "</ul>"
    return f"""<section class="hero ai" id="top" aria-labelledby="hero-title"><div class="wrap">
<p class="pre">European funding advisors · Madrid · Brussels · <span>Funding Assistant · AI</span></p>
<h1 id="hero-title" class="long">Unlock EU funding for your company and bid for public tenders across Europe.</h1>
<p class="lead" data-it-text="Chiedi al nostro assistente IA per i finanziamenti informazioni su bandi UE, gare d'appalto in tutta Europa, i nostri progetti europei o i nostri servizi, oppure parti da uno dei temi principali." data-pt-text="Pergunte ao nosso assistente de IA para financiamento sobre concursos da UE, concursos públicos em toda a Europa, o Interreg Espanha-Portugal, os nossos projetos europeus ou os nossos serviços, ou comece por um dos temas principais.">Ask our AI Funding Assistant about EU calls, public tenders across Europe, grants in Spain, our European projects or our services, or start from one of the {len(C.TOPICS)} key topics.</p>
<div class="actions hero-cta"><a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Book a meeting</a><a class="btn ghost" href="#services">See our services</a></div>
{proof("d")}
<form class="ask" id="ai-ask" role="search" action="{C.CALLS}/" method="get">
<span class="ic" aria-hidden="true">{SPARK_SVG}</span>
<label for="ai-q" class="vh">Your question</label><input id="ai-q" name="q" type="text" autocomplete="off" maxlength="1000" placeholder="Ask about EU funding, public tenders, grants or our services…" title="Ask about EU funding…"><script>(function(i){{if(i&&innerWidth<480&&i.title)i.placeholder=i.title}})(document.getElementById("ai-q"))</script>
<button type="submit" aria-label="Send">{SEND_SVG}</button></form>
{proof("m")}
<nav class="tchips" aria-label="Key topics">{top}<button type="button" class="tchip more" aria-expanded="false" aria-controls="tall">See all {len(C.TOPICS)} topics</button></nav>
<div class="tall" id="tall" hidden><div class="tgrid">{groups}</div></div>
<p class="ai-note">AI answers can be wrong: always check the official source. Prefer a person? <a href="{C.BOOK}" target="_blank" rel="noopener">Talk to an expert ↗</a></p>
{kpis}</div></section>"""


def home(live, themes, ay=None):
    st = live.get("stats", {})
    stats = ""
    if st:
        stats = (f'<ul class="stats"><li><strong>{st["open"]:,}</strong>EU calls open now</li><li><strong>{st["forthcoming"]:,}</strong>forthcoming calls</li>'
                 f'<li><strong>{st["closingIn30Days"]}</strong>closing in 30 days</li><li><strong>{st["programmes"]}</strong>EU programmes tracked</li></ul>')
    today = date.today()
    soon30 = None
    if live.get("calls"):  # same rule as calls./closing-soon/: open, deadline between today and 30 days ahead
        soon30 = sum(1 for c in live["calls"] if c.get("status") == "open" and c.get("deadline")
                     and 0 <= (date.fromisoformat(c["deadline"][:10]) - today).days <= 30)
    h = ai_hero(st, ay, soon30, live.get("tenders"))
    svc = "".join(f'<a class="card top" href="/{s}/"><div class="num">0{i + 1}</div><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="go">Learn more →</span></a>'
                  for i, (s, t, d) in enumerate(C.SERVICES))
    explore = "".join(f'<a class="card" href="{u}" target="_blank" rel="noopener"><div class="ic" aria-hidden="true">{ic}</div><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="go">Explore ↗</span></a>'
                      for t, d, u, ic in C.EXPLORE)
    soon = "".join(f'<li><span class="d">{fmt(c["deadline"])}</span><span><a href="{C.CALLS}/call/{re.sub(r"[^a-z0-9]+", "-", c["id"].lower()).strip("-")}/">{escape(c["title"])}</a><small>{escape(c["id"])}</small></span></li>'
                   for c in live.get("soon", []))
    # Fill the news and events columns until they are about as long as "Closing soon" (weight ≈ lines of text per item)
    def weight(title):
        return 2.3 + -(-len(title or "") // 34)

    def fit(items, budget):
        out, used = [], 0.0
        for it in items:
            w = weight(it.get("title_es") or it.get("title"))
            if out and used + w / 2 > budget:
                break
            out.append(it)
            used += w
        return out
    budget = max(sum(weight(c["title"]) for c in live.get("soon", [])), 12)
    news = "".join(f'<li><span class="d">{fmt(n["date"])}</span><span><a href="{escape(n["url"])}">{escape(n["title"])}</a><small>{escape(n["category"])}</small></span></li>'
                   for n in fit(live.get("news", []), budget))
    evs = "".join(f'<li><span class="d">{fmt(e["start"])}</span><span><a href="{C.EVENTS}/">{escape(e["title"])}</a><small>{escape(e.get("location") or e.get("mode") or "")}</small></span></li>'
                  for e in fit(live.get("events", []), budget))
    upd = fmt(st["updated"]) if st.get("updated") else ""
    live_band = f"""<section class="band alt"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Live from our platforms{f' · updated {upd}' if upd else ''}</p><h2>What's happening in EU funding</h2>
<p class="sub">Deadlines, news and events, refreshed automatically from the European Commission and our editorial team.</p>
<div class="grid g3 livegrid"><div class="panel"><h3><a href="{C.CALLS}/closing-soon/">Closing soon</a></h3><ul class="list">{soon}</ul><a class="more" href="{C.CALLS}/">All open calls →</a></div>
<div class="panel"><h3><a href="{C.NEWS}/">Latest news</a></h3><ul class="list">{news}</ul><a class="more" href="{C.NEWS}/">EU Funding News →</a></div>
<div class="panel"><h3><a href="{C.EVENTS}/">Upcoming events</a></h3><ul class="list">{evs}</ul><a class="more" href="{C.EVENTS}/">All events →</a></div></div></div></section>"""
    vc = "".join(f'<div class="card"><div class="ic" aria-hidden="true">{i}</div><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for i, t, d in C.VC_DOMAINS)
    services = f"""<section class="band alt" id="services"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Our services</p><h2>From the right call to a funded project</h2><p class="sub">Four complementary services that take you from strategy to signed grant agreement, public contract or investment.</p><div class="grid g2">{svc}</div></div></section>"""
    who = f"""
<section class="band"><div class="wrap split"><div><p class="kicker" style="color:var(--gold2)">Who we are</p><h2>Senior advisors for EU grants, loans and equity</h2>
<p class="sub" style="margin-bottom:0">{escape(C.TEAM)}</p></div><blockquote class="quote"><p>{escape(C.PARTNER_QUOTE)}</p><cite>Emilio Mulet, Managing Partner</cite></blockquote></div></section>"""
    # Order (D-02; the calendar stays first, Emilio, 2 Jan 2027): calendar, what we do, services, proof (team and projects), tools by country, news, contact
    body = agenda_band(live.get("agenda")) + h + services + who + projects_band() + benchmark_band() + ayudas_band(ay) + spain_tenders_band(live.get("tenders_es")) + italy_grants_band(live.get("agevolazioni_it")) + italy_tenders_band(live.get("tenders_it")) + pt_grants_band(live.get("apoios_pt")) + portugal_tenders_band(live.get("tenders_pt")) + interreg_pt_band(live.get("tenders")) + tenders_band(live.get("tenders")) + f"""
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">An insider's guide</p><h2>How European funding works</h2><p class="sub">{escape(C.HOW_FUNDING)}</p><div class="grid g3">{explore}</div></div></section>
{live_band}
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">The gateway to European venture capital</p><h2>How EIF capital reaches your company</h2>
<div class="split"><div class="prose"><p>{escape(C.EIF_TEXT[0])}</p><p>{escape(C.EIF_TEXT[1])}</p></div><div class="prose"><h3>InvestEU</h3><p>{escape(C.INVESTEU_TEXT)}</p></div></div>
<div class="flow"><div><b>1</b><strong>European Investment Fund</strong><span>Acts as cornerstone investor</span></div><div><b>2</b><strong>Private VC funds</strong><span>Receive EIF capital</span></div><div><b>3</b><strong>High-growth companies</strong><span>Raise from EIF-backed VCs</span></div></div>
<h3 style="margin-top:40px">Are you investment ready?</h3><p class="sub" style="margin-bottom:20px">Professional VC investors run rigorous due diligence. Investment readiness means preparing your company to meet their standards in four domains.</p>
<div class="grid g4">{vc}</div><div class="actions"><a class="btn" href="/investment-readiness/">Become fundable →</a></div></div></section>
{offices_band(alt=False)}{tools_band()}{cta()}"""
    return page("/", "EU Funding Advisors in Madrid & Brussels | Ullswater",
                "European funding advisors in Madrid and Brussels: we match projects with EU grants, EIB loans and EIF-backed capital, build consortia and write winning Horizon Europe, EIC and Digital Europe proposals.",
                body, themes, "home")


def investment_readiness(themes):
    pillars = "".join(f'<div class="card top"><div class="num">Pillar {i + 1}</div><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for i, (t, d) in enumerate(C.PILLARS))
    phases = ""
    for ph, t, intro, items in C.PHASES:
        inner = "".join(f"<dt>{escape(a)}</dt><dd>{escape(b)}</dd>" for a, b in items) if items else ""
        phases += f'<div class="phase"><div class="ph">{ph}</div><div><h3>{escape(t)}</h3><p style="margin:0;color:var(--muted)">{escape(intro)}</p>{("<dl>" + inner + "</dl>") if inner else ('<div class="grid g3" style="margin-top:16px">' + pillars + "</div>")}</div></div>'
    links = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{escape(t)} ↗</a></li>' for t, u in C.IR_LINKS)
    body = hero("Service", "Investment Readiness", "Prepare your company and your proposal to meet the standards of EU evaluators, the EIB and EIF-backed investors.", crumbs("Investment Readiness"),
                actions=f'<a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Book a readiness review</a><a class="btn ghost" href="{C.CALLS}/review/">Try the free AI pre-check</a>') + f"""
<section class="band"><div class="wrap split"><div class="prose">{''.join(f'<p>{escape(p)}</p>' for p in C.IR_INTRO)}</div>
<div><div class="panel"><h3>What funders need to see</h3><p style="color:var(--muted);margin-top:0">{escape(C.IR_NEED)}</p><h3 style="margin-top:22px">Common stumbling blocks we help you avoid</h3><ul class="check warn">{''.join(f'<li>{escape(x)}</li>' for x in C.IR_PITFALLS)}</ul></div></div></div></section>
<section class="band alt"><div class="wrap narrow"><blockquote class="quote">{escape(C.IR_QUOTE)}<cite>Emilio Mulet, Managing Partner, Ullswater Investments</cite></blockquote></div></section>
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">A visual guide</p><h2>Keys to an excellent proposal</h2><p class="sub">EU evaluators and investment managers review many applications against tight deadlines. They look for proposals that are clear, coherent and easy to assess.</p>
{phases}<div class="panel" style="margin-top:20px"><h3>Useful official resources</h3><ul class="check">{links}</ul></div></div></section>
{cta("Ready to submit your proposal?", "Book an Investment Readiness review: we check strategic alignment, viability and presentation before you submit.", "Book a review")}"""
    return page("/investment-readiness/", "Investment Readiness for EU grants, EIB loans and EIF-backed VC | Ullswater Investments",
                "Prepare your company and proposal for EU evaluators, the EIB and EIF-backed investors: strategic alignment, viability and professional execution.", body, themes, "services",
                {"@context": "https://schema.org", "@type": "Service", "name": "Investment Readiness", "provider": {"@id": BASE + "/#org"}, "areaServed": "Europe"})


def fund_matching(themes):
    pil = ""
    for t, d, rows in C.FM_PILLARS:
        pil += f'<div class="card top"><h3>Matching with {escape(t.lower())}</h3><p>{escape(d)}</p>' + "".join(f'<p><b style="color:var(--navy)">{escape(a)}.</b> {escape(b)}</p>' for a, b in rows) + "</div>"

    def progs(items):
        return "".join(f'<a class="card" href="{u}" target="_blank" rel="noopener"><span class="tag">{escape(w)}</span><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="go">Official site ↗</span></a>' for t, d, w, u in items)
    gw = "".join(f'<a class="card" href="{u}" target="_blank" rel="noopener"><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="go">Visit ↗</span></a>' for t, d, u in C.FM_GATEWAYS)
    body = hero("Service", "EU Fund Matching", "Expert advice on EU grants, loans and capital. We navigate European funding to secure the right financing for your project and your business.", crumbs("EU Fund Matching"),
                actions=f'<a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Schedule a consultation</a><a class="btn ghost" href="{C.CALLS}/finder/">Try the Fund Finder</a>') + f"""
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Our matching expertise</p><h2>Grants, loans and capital</h2><p class="sub">{escape(C.FM_INTRO)}</p><div class="grid g3">{pil}</div></div></section>
<section class="band alt"><div class="wrap"><p class="kicker" style="color:var(--gold2)">The European funding ecosystem</p><h2>Direct management: funds managed by the European Commission</h2>
<p class="sub">Competitive calls at European level, ideal for innovation, research and technology development.</p><div class="grid g3">{progs(C.FM_DIRECT)}</div>
<h2 style="margin-top:56px">Shared management: funds managed nationally and regionally</h2><p class="sub">Funds allocated to Member States and managed by their own agencies, key for regional and sectoral development.</p><div class="grid g3">{progs(C.FM_SHARED)}</div></div></section>
<section class="band"><div class="wrap"><h2>Where to start</h2><p class="sub">Three gateways to EU grants, EIB loans and the InvestEU guarantee.</p><div class="grid g3">{gw}</div></div></section>
{tools_band()}{cta("Unlock European funding for your growth", "Tell us about your project and we will map the instruments and calls that fit.", "Schedule a consultation")}"""
    return page("/eu-fund-matching/", "EU Fund Matching: the right EU grant, loan or equity for your project | Ullswater Investments",
                "We match your project with the right EU programme and call: Horizon Europe, Digital Europe, LIFE, EIB loans, InvestEU and EIF-backed venture capital.", body, themes, "services",
                {"@context": "https://schema.org", "@type": "Service", "name": "EU Fund Matching", "provider": {"@id": BASE + "/#org"}, "areaServed": "Europe"})


def programme_page(slug, themes):
    """Service page for one programme (SEO audit Dec 2026, S-09): intent in the h1, scope, who it is for, process, the
    European projects Ullswater takes part in, buyer questions, links to the related guides (S-10) and a Service schema."""
    d = C.PROGRAMME_PAGES[slug]
    path = f"/{slug}/"

    def cards(items):
        return "".join(f'<div class="card"><h3>{escape(t)}</h3><p>{escape(x)}</p></div>' for t, x in items)
    steps = "".join(f'<div><b aria-hidden="true">{i}</b><strong>{escape(t)}</strong><span>{escape(x)}</span></div>' for i, (t, x) in enumerate(d["steps"], 1))
    projects = "".join(f'<a class="card" href="{project_url(p)}"><span class="tag">{escape(p["programme"])}</span><h3>{escape(p["acronym"])}</h3>'
                       f'<p>{escape(p["role"])}</p></a>' for p in C.PROJECTS if p.get("live"))
    guide_names = {s_: t for s_, t, *_ in guides.GUIDES}
    glinks = "".join(f'<li><a href="/guides/{g}/">{escape(guide_names.get(g, g))}: open calls and deadlines</a></li>' for g in d["guides"] if g in guide_names)
    faq = "".join(f'<details class="mod"><summary>{escape(q)}</summary><p style="padding:0 22px 16px;margin:0;color:var(--muted)">{escape(a)}</p></details>' for q, a in d["faq"])
    body = hero("Service", escape(d["title"]), escape(d["lead"]), crumbs(d["name"]),
                actions=f'<a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Book a first call</a><a class="btn ghost" href="mailto:{C.EMAIL}">Email us</a>') + f"""
<section class="band"><div class="wrap"><h2>What we do</h2><div class="grid g3">{cards(d["does"])}</div>
<h3 style="margin-top:32px">What we do not do</h3><ul>{"".join(f"<li>{escape(x)}</li>" for x in d["doesnt"])}</ul></div></section>
<section class="band alt"><div class="wrap"><h2>Who it is for</h2><div class="grid g3">{cards(d["who"])}</div></div></section>
<section class="band"><div class="wrap"><h2>How we work</h2><div class="flow f4">{steps}</div></div></section>
<section class="band alt"><div class="wrap"><h2>Who you work with</h2><p class="sub">{escape(C.TEAM)}</p>
<p>The work is led by <a href="/about/#emilio-mulet">Emilio Mulet, Managing Partner</a>, from our offices in Madrid and Brussels.</p>
<p><b>Our team:</b> {escape(", ".join(C.TEAM_MEMBERS))}.</p>
<h3 style="margin-top:28px">European projects we take part in</h3><div class="grid g3">{projects}</div><p><a href="/projects/">All our European projects →</a></p></div></section>
<section class="band"><div class="wrap"><h2>Open calls and deadlines</h2><p class="sub">Our data-driven guides list every open and forthcoming topic, updated daily from the European Commission.</p><ul>{glinks}</ul></div></section>
<section class="band alt"><div class="wrap"><h2>Questions before you start</h2>{faq}</div></section>
{cta("Tell us about your project", "A first call is free: we will tell you honestly whether the programme fits and what it would take.", "Book a first call")}"""
    ld = [{"@context": "https://schema.org", "@type": "Service", "@id": BASE + path + "#service", "name": d["name"], "serviceType": d["name"],
           "description": d["desc"], "provider": {"@id": BASE + "/#org"}, "areaServed": "Europe", "url": BASE + path},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]}]
    return page(path, d["seo_title"], d["desc"], body, themes, "services", ld)


def tender_readiness(themes, live=None):
    tn = (live or {}).get("tenders") or {}
    steps = "".join(f'<div><b aria-hidden="true">{i}</b><strong>{escape(t)}</strong><span>{escape(d)}</span></div>' for i, t, d in C.TR_STEPS)

    def cards(items, cls=""):
        return "".join(f'<div class="card {cls}"><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for t, d in items)
    live_line = (f'<p class="sub">Right now: <b>{tn["total"]}</b> open public tenders in Europe, <b>{tn["eu"]}</b> of them from the EU institutions and agencies.</p>'
                 if tn.get("total") else "")
    body = hero("Service", "Tender Readiness", escape(C.TR_INTRO), crumbs("Tender Readiness"),
                actions=f'<a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Book a meeting</a><a class="btn ghost" href="{C.TENDERS}/">Search open tenders</a>') + f"""
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">Public procurement</p><h2>Why tenders deserve a place in your strategy</h2>{live_line}<div class="grid g3">{cards(C.TR_WHY, 'top')}</div></div></section>
<section class="band alt"><div class="wrap"><h2>How we work</h2><p class="sub">From the right tender to a submitted offer, with you at every step.</p><div class="flow f4">{steps}</div></div></section>
<section class="band"><div class="wrap"><h2>Which tenders</h2><p class="sub">We work on the three families of European public contracts.</p><div class="grid g3">{cards(C.TR_WHAT)}</div>
<div class="actions" style="margin-top:22px;align-items:center;gap:18px"><a class="btn" href="{C.TENDERS}/">Open tenders in Europe</a><a href="{C.TENDERS}/country/eu/">Tenders of the EU institutions →</a><a href="{C.TENDERS}/es/espana/" data-no-it>Tenders in Spain →</a></div></div></section>
<section class="band alt" id="factsheets" data-no-it><div class="wrap"><p class="kicker" style="color:var(--gold2)">Spain · free</p><h2>Tenders read in full, with a free «can you win it?» diagnosis</h2>
<p class="sub">For public tenders in Spain we read every official document (administrative and technical specifications and their annexes) and publish our own factsheet: what is being bought, the value, the solvency required, how the 100 points are awarded, the deadlines, the risks and the inconsistencies between documents, citing document and page. Each factsheet comes with a PDF, an assistant that answers your questions about that tender and a free diagnosis that tells you whether you qualify and what score and price you need to win.</p>
<div class="actions" style="margin-top:18px"><a class="btn" href="{C.TENDERS}/es/espana/fichas/">See the tenders we have analysed</a><a class="btn line" href="{C.TENDERS}/es/espana/">Every open tender in Spain</a></div></div></section>
<section class="band"><div class="wrap"><h2>Questions about public tenders</h2><div class="grid g2">{cards(C.TR_FAQ)}</div></div></section>
{cta("Is there a tender you want to win?", "Send us the link: we will tell you within 48 hours whether it is worth bidding and what it takes.", "Book a meeting")}"""
    return page("/tender-readiness/", "Tender Readiness: win EU and national public tenders | Ullswater Investments",
                "Bid/no-bid analysis, offer writing and consortium building for tenders of the EU institutions and for national public tenders published in TED.", body, themes, "services",
                {"@context": "https://schema.org", "@type": "Service", "@id": BASE + "/tender-readiness/#service", "name": "Tender Readiness", "alternateName": "Asesoramiento en licitaciones públicas",
                 "provider": {"@id": BASE + "/#org"}, "url": BASE + "/tender-readiness/", "description": C.TR_INTRO,
                 "areaServed": [{"@type": "Country", "name": "Spain"}, {"@type": "Place", "name": "European Union"}],
                 "serviceType": "Public procurement bid support", "audience": {"@type": "BusinessAudience", "name": "Companies and SMEs bidding for public contracts"},
                 "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Tender Readiness", "itemListElement": [
                     {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for _, n, _ in C.TR_STEPS] + [
                     {"@type": "Offer", "price": "0", "priceCurrency": "EUR", "itemOffered": {"@type": "Service", "name": "Free tender factsheets and «can you win it?» diagnosis", "url": C.TENDERS + "/es/espana/fichas/"}}]}})


def strategic_positioning(themes):
    proc = "".join(f'<div><b aria-hidden="true">{i}</b><strong>{escape(t)}</strong><span>{escape(d)}</span></div>' for i, t, d in C.SP_PROCESS)

    def cards(items, cls=""):
        return "".join(f'<div class="card {cls}"><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for t, d in items)
    body = hero("Service", "Strategic Positioning", escape(C.SP_INTRO), crumbs("Strategic Positioning"),
                actions=f'<a class="btn" href="{C.BOOK}" target="_blank" rel="noopener">Contact us</a>') + f"""
<section class="band"><div class="wrap"><p class="kicker" style="color:var(--gold2)">A vast landscape of opportunity</p><h2>Your path to success: a proven process</h2><p class="sub">{escape(C.SP_BUDGET)} We guide clients through each phase, turning an idea into a fundable project aligned with the logic and priorities of the EU ecosystem.</p>
<div class="flow f4">{proc}</div></div></section>
<section class="band alt"><div class="wrap"><h2>Why expert advice matters</h2><p class="sub">Navigating the EU ecosystem demands focus and expertise most companies cannot spare.</p><div class="grid g3">{cards(C.SP_WHY, 'top')}</div></div></section>
<section class="band"><div class="wrap"><h2>The strategic value of visibility</h2><p class="sub">Being known and respected by the European Commission or the EIB is not marketing: it is a competitive advantage.</p><div class="grid g3">{cards(C.SP_VALUE)}</div></div></section>
<section class="band alt"><div class="wrap"><h2>How we elevate your European positioning</h2><p class="sub">We act as your strategic partner in Brussels and beyond, building long-term influence and reputation at European level.</p><div class="grid g2">{cards(C.SP_HOW, 'top')}</div></div></section>
{cta("Ready to elevate your European strategy?", "Partner with Ullswater Investments to navigate the EU landscape and secure your position.", "Contact us")}"""
    return page("/strategic-positioning/", "Strategic Positioning in the EU funding ecosystem | Ullswater Investments",
                "How Ullswater Investments helps companies and research organisations become visible, credible partners for the European Commission, the EIB and EU consortia.", body, themes, "services",
                {"@context": "https://schema.org", "@type": "Service", "name": "Strategic Positioning", "provider": {"@id": BASE + "/#org"}, "areaServed": "Europe"})


def about(themes):
    secs = "".join(f"<h2>{escape(t)}</h2><p>{escape(d)}</p>" for t, d in C.ABOUT_SECTIONS)
    facts = "".join(f"<dt>{escape(a)}</dt><dd>{escape(b)}</dd>" for a, b in C.FACTS) + f'<dt>Contact</dt><dd><a href="mailto:{C.EMAIL}">{C.EMAIL}</a></dd>'
    body = hero("About", "About Ullswater Investments", escape(C.ABOUT_INTRO), crumbs("About")) + f"""
<section class="band"><div class="wrap split"><div class="prose">{secs}</div><div><h2>Company facts</h2><dl class="facts">{facts}</dl>
<p style="color:var(--muted);font-size:14px;margin-top:12px">Last reviewed: {fmt(date.today().isoformat())}</p></div></div></section>
{offices_band(alt=True)}{cta()}"""
    return page("/about/", "About Ullswater Investments: EU funding advisors in Madrid", "Ullswater Investments S.L. is a Madrid-based European funding advisory and venture-building firm for SMEs, start-ups, technology centres and consortia.",
                body, themes, "about", {"@context": "https://schema.org", "@type": "AboutPage", "url": BASE + "/about/", "mainEntity": {"@id": BASE + "/#org"}})


def courses(themes):
    mods = "".join(f'<details class="mod"{" open" if i == 0 else ""}><summary><span>Module {i + 1}</span>{escape(t)}</summary><ol>'
                   + "".join(f"<li><b>{escape(a)}</b><p>{escape(b)}</p></li>" for a, b in items) + "</ol></details>" for i, (t, items) in enumerate(C.MODULES))
    mail = f"mailto:{C.EMAIL}?subject=Executive%20Programme%20-%20Defence%20and%20Dual-Use"
    body = hero("Executive training", escape(C.COURSE_TITLE), escape(C.COURSE_SUB) + ". " + escape(C.COURSE_FOR), crumbs("Courses"),
                actions=f'<a class="btn" href="{mail}">Request programme information</a>') + f"""
<section class="band"><div class="wrap narrow"><h2>Programme</h2><p class="sub">Six modules covering the strategic framework, the European Defence Fund, synergies with other EU instruments, proposal writing, project management and technology trends.</p>{mods}</div></section>
{cta("Bring the programme to your organisation", "In-company and open editions, in English or Spanish.", "Book a meeting")}"""
    return page("/courses/", "Executive Programme in EU Funding for Defence and Dual-Use | Ullswater Investments",
                "Six-module executive programme on financing defence, security and dual-use technology projects with EU funds: EDF, EDIP, Horizon Europe Cluster 3 and more.", body, themes, "courses",
                {"@context": "https://schema.org", "@type": "Course", "name": C.COURSE_TITLE, "description": C.COURSE_FOR, "provider": {"@id": BASE + "/#org"}, "inLanguage": ["en", "es"]})


def archive_pages(themes):
    arch = json.loads((ROOT / "content" / "news_archive.json").read_text(encoding="utf-8"))
    out = {}
    tiles = ""
    for key, a in arch.items():
        items = "".join(f'<article class="card"><span class="tag">{escape(i["category"])}</span><h3>{escape(i["title"])}</h3><p>{escape(i["summary"])}</p>'
                        + (f'<a class="go" href="{escape(i["url"])}" target="_blank" rel="noopener">Source ↗</a>' if i["url"] else "") + "</article>" for i in a["items"])
        body = hero("EU funding news archive", escape(a["title"]), f'{len(a["items"])} key developments for innovators, researchers and SMEs ({escape(a["period"])}). For current news, see EU Funding News.',
                    f'<div class="crumbs"><a href="/">Home</a> › <a href="{C.NEWS}/">EU Funding News</a> › ' + escape(a["period"]) + "</div>",
                    actions=f'<a class="btn" href="{C.NEWS}/">Latest EU funding news →</a>') + f'<section class="band"><div class="wrap"><div class="grid g3">{items}</div></div></section>'
        path = f"/news/archive/{key}/"
        out[path] = page(path, f"{a['title']} | Ullswater Investments", f"Archive briefing: {len(a['items'])} EU funding and policy developments, {a['period']}.", body, themes)
        tiles += f'<a class="card" href="{path}"><h3>{escape(a["period"])}</h3><p>{len(a["items"])} news items</p><span class="go">Read →</span></a>'
    body = hero("News archive", "EU funding news archive", "Earlier monthly briefings, kept for reference. Current news is published daily on EU Funding News.", crumbs("News archive"),
                actions=f'<a class="btn" href="{C.NEWS}/">EU Funding News →</a>') + f'<section class="band"><div class="wrap"><div class="grid g3">{tiles}</div></div></section>'
    # Audit Dec 2026, item 16: the archive index stopped in Nov 2025. It now redirects to EU Funding News (stubs written in main());
    # the two monthly briefings stay online because the old Google Sites URLs point to them.
    return out


def privacy(themes):
    body = hero("Legal", "Privacy policy", "How Ullswater Investments S.L. handles personal data on this website and on its subdomains.", crumbs("Privacy")) + f"""
<section class="band"><div class="wrap narrow prose">
<h2>Data controller</h2><p>Ullswater Investments S.L. (CIF B10740942), Calle Ramírez de Arellano 17, 28043 Madrid, Spain. Contact: <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>.</p>
<h2>What we collect and why</h2><ul>
<li><b>Contact and meetings.</b> When you email us or book a meeting we use your name, email and message to reply and to provide our services (legal basis: your request and our legitimate interest in answering it).</li>
<li><b>Email alerts.</b> If you subscribe on calls.ullswaterinvestments.com we store your email and keywords to send the weekly digest. Subscriptions are confirmed by double opt-in and you can unsubscribe at any time from any email (legal basis: consent).</li>
<li><b>Partner board and directory.</b> Requests and profiles you submit are reviewed by us before publication. Only the organisation details you agree to publish are shown; your email is never published and contact goes through us (legal basis: consent).</li>
<li><b>Event summaries, webinars and LinkedIn forms.</b> If you request one of our summaries (for example, the Spanish-language summary of an EU info day), register for one of our webinars or fill in a Ullswater Investments form on LinkedIn, we store your name, email, organisation, job title and the interests you select in order to send you what you asked for and, only if you ticked it, to invite you to a session or contact you about your project (legal basis: consent). You can withdraw at any time by replying to any of our emails or writing to us.</li>
<li><b>AI assistant ("Asistente de ayudas") and AI pre-check.</b> The chat assistant on our websites is an AI system, as it states when you open it. Your questions and the conversation of the current browser tab are sent to Anthropic's Claude API, and, as a fallback, to models run on Cloudflare Workers AI, to generate the answer; the AI pre-check uses Cloudflare Workers AI. To improve the service and understand which topics interest our visitors, we keep an anonymous record of each chat exchange (the question, the assistant's answer, a random code that groups the questions of one conversation, the page, language and country, the tools used and technical data such as response time) for 12 months, in Cloudflare and in a Google Sheets spreadsheet of Ullswater, after which it is deleted automatically. The record is not linked to your name, email or IP address, and email addresses, phone numbers and ID or bank account numbers typed in the chat are removed before it is saved. We do not store your IP address: limits on the number of questions use a daily, irreversible code that is deleted after 2 days. Please do not type personal or confidential data. Legal basis: our legitimate interest in answering your questions and improving the service.</li>
</ul>
<h2>Processors</h2><p>Google (Workspace: Forms, Sheets, Gmail, and the anonymous record of chat conversations), Microsoft (Outlook and Teams, for meeting bookings), LinkedIn (lead forms and advertising), Cloudflare (DNS, security, AI inference and the assistant's question log), Anthropic (Claude API, for the AI assistant) and GitHub (website hosting) process data on our behalf under their data processing terms. Some of them are based in the United States; those transfers are covered by the safeguards in their data processing terms, such as the European Commission's standard contractual clauses.</p>
<h2>Retention</h2><p>We keep data for as long as needed for the purpose for which it was collected, or until you withdraw consent or ask us to delete it.</p>
<h2>Your rights</h2><p>You can request access, rectification, erasure, restriction, portability or object to processing by writing to <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>. You may also lodge a complaint with the Spanish Data Protection Agency (<a href="https://www.aepd.es/" rel="noopener">AEPD</a>).</p>
<h2>Cookies</h2><p>This website does not use advertising or tracking cookies. Fonts are loaded from Google Fonts.</p>
<p style="color:var(--muted);font-size:14px">Last updated: {fmt(date.today().isoformat())}</p></div></section>"""
    return page("/privacy/", "Privacy policy | Ullswater Investments", "Privacy policy of Ullswater Investments S.L.", body, themes)


def accessibility(themes):
    """Accessibility statement (audit Dec 2026, item 93)."""
    body = hero("Accessibility", "Accessibility statement", "We want everyone to be able to use our websites, including people who use screen readers, keyboards or zoom.", crumbs("Accessibility")) + f"""
<section class="band"><div class="wrap narrow"><div class="prose">
<h2>What we do</h2><p>Our websites (www, calls and tenders) aim to meet the Web Content Accessibility Guidelines (WCAG) 2.1, level AA. Every page has a skip link, headings in order, text alternatives for images, labelled form fields, visible keyboard focus and colours checked for contrast. The automatic accessibility score of our main pages is between 94 and 100 out of 100.</p>
<h2>Known limitations</h2><p>Some official tender documents and call documents are scanned PDF files published by the contracting authorities, which screen readers cannot read. The AI assistant answers in text that screen readers can read, but long answers may take a few seconds to appear.</p>
<h2>Tell us about a problem</h2><p>If you find a page or a document you cannot use, write to <a href="mailto:{C.EMAIL}">{C.EMAIL}</a>. We will answer within 10 working days and, if we can, send you the information in another format.</p>
<p>Last review: December 2026.</p></div></div></section>"""
    return page("/accessibility/", "Accessibility statement | Ullswater Investments", "Accessibility statement of the Ullswater Investments websites: what we do, known limitations and how to report a problem.", body, themes)


def legal(themes):
    body = hero("Legal", "Legal notice", "Information required by Spanish Law 34/2002 on information society services (LSSI).", crumbs("Legal notice")) + f"""
<section class="band"><div class="wrap narrow"><dl class="facts"><dt>Owner</dt><dd>Ullswater Investments S.L.</dd><dt>CIF</dt><dd>B10740942</dd><dt>Registered office</dt><dd>Calle Costa Brava 15, 2º C, 28034 Madrid, Spain</dd><dt>Madrid office</dt><dd>Calle Ramírez de Arellano 17, 28043 Madrid, Spain</dd><dt>Commercial register</dt><dd>Registro Mercantil de Madrid · Volume (tomo) 43677, Folio 86, Sheet (hoja) M-771032 · incorporated on 27 May 2022</dd><dt>EUID</dt><dd>ES28065.082075421</dd><dt>Brussels office</dt><dd>Square de Meeûs 37, 1000 Brussels, Belgium</dd>
<dt>Email</dt><dd><a href="mailto:{C.EMAIL}">{C.EMAIL}</a></dd></dl>
<div class="prose" style="margin-top:28px"><p>Information on EU calls, news and events is compiled from official sources and is provided for guidance only. Always check the official call documents before applying.
Links to third-party websites are provided for convenience; we are not responsible for their content.</p></div></div></section>"""
    return page("/legal/", "Legal notice | Ullswater Investments", "Legal notice of Ullswater Investments S.L.", body, themes)


def redirect_stub(target):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Moved</title><meta name="robots" content="noindex"><link rel="canonical" href="{escape(target if target.startswith('http') else BASE + target)}">
<meta http-equiv="refresh" content="0;url={escape(target)}"><script>location.replace({json.dumps(target)}+location.search+location.hash)</script></head>
<body><p>This page has moved to <a href="{escape(target)}">{escape(target)}</a>.</p></body></html>"""


BC_NAMES = {"es": {"Home": "Inicio", "EU funding guides": "Guías de financiación UE", "News archive": "Archivo de noticias"},
            "it": {"Home": "Home", "EU funding guides": "Guide ai finanziamenti UE", "News archive": "Archivio notizie"},
            "pt": {"Home": "Início", "EU funding guides": "Guias de financiamento da UE", "News archive": "Arquivo de notícias"}}


def es_breadcrumbs(h, lang="es"):
    """Point the BreadcrumbList of a Spanish (or Italian) page to the /es/ (/it/) URLs, with translated names."""
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    tm = re.search(r"<title>(.*?)</title>", h, re.S)
    if not m or not tm:
        return h
    try:
        lds = json.loads(m.group(1))
    except ValueError:
        return h
    if not isinstance(lds, list):
        return h
    from html import unescape
    es_title = re.split(r" [|·] Ullswater", unescape(tm.group(1)))[0].strip()
    names = BC_NAMES[lang]
    for x in lds:
        if x.get("@type") == "BreadcrumbList":
            items = x["itemListElement"]
            for i, it in enumerate(items):
                it["item"] = it["item"].replace(BASE + "/", f"{BASE}/{lang}/", 1) if not it["item"].startswith(f"{BASE}/{lang}/") else it["item"]
                it["name"] = es_title if i == len(items) - 1 else names.get(it["name"], it["name"])
    return h[:m.start(1)] + json.dumps(lds, ensure_ascii=False) + h[m.end(1):]


def _hold_untranslated(out, src, translate, t, lang):
    """SEO audit Dec 2026, S-15: a translated page that still has English text (no API key, or the API failed) is published
    with noindex,follow, so it stays out of the index and the sitemap until the next build translates it."""
    if not t.missing:
        return out
    left, held = dict(t.missing), []
    for p, h in src.items():
        t.missing = {}
        translate(h, p)
        if t.missing:
            held.append(p)
    t.missing = left
    if len(held) > 0.2 * len(src):
        # Untranslated text on most pages means a shared block (menu, footer) is new and the API did not run: taking the
        # whole language out of the index for a day would hurt more than a few English words. Publish and say so.
        print(f"{lang}: WARNING {len(held)} of {len(src)} pages have untranslated text (shared block?); not held out of the index")
        return out
    for p in held:
        out[p] = _set_noindex(out[p])
    print(f"{lang}: {len(held)} pages with untranslated text held out of the index:", ", ".join(held[:8]) + (" …" if len(held) > 8 else ""))
    return out


def build_es(pages, live=None):
    """Write the Spanish twin of every page under /es/. New texts are translated with the API when a key is available."""
    t = i18n.Translator()
    live = live or {}
    for n in live.get("news", []):
        for k in ("title", "summary", "category"):
            t.add_exact(n.get(k), n.get(k + "_es"))
    for e in live.get("events", []):
        for k in ("title", "summary", "location"):
            t.add_exact(e.get(k), e.get(k + "_es"))
    for x in (live.get("agenda") or {}).get("next", []):
        for k in ("title", "place"):
            t.add_exact(x.get(k), x.get(k + "_es"))
    es_paths = set(pages)
    out = {p: i18n.to_es(h, p, es_paths, t) for p, h in pages.items()}
    if t.missing and i18n.translate_missing(t):
        t.missing = {}
        out = {p: i18n.to_es(h, p, es_paths, t) for p, h in pages.items()}
    out = _hold_untranslated(out, pages, lambda h, p: i18n.to_es(h, p, es_paths, t), t, "es")
    out = {p: es_breadcrumbs(h) for p, h in out.items()}
    for p, h in out.items():
        d = SITE / "es" / p.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(h, encoding="utf-8")
    (ROOT / "content" / "i18n_es_missing.json").write_text(json.dumps(sorted(t.missing), ensure_ascii=False, indent=0), encoding="utf-8")
    return len(out), len(t.missing)


REVIEW_BANNER = {"it": "Versione italiana in revisione, non ancora pubblicata.", "pt": "Versão portuguesa em revisão, ainda não publicada."}


def intl_page(h, path, lang="it"):
    """Italian/Portuguese-only adjustments before translation: the IT/PT entries of the language switcher and, in review mode,
    noindex, no hreflang (so the language redirect never takes the reviewer away) and a review banner."""
    if f'data-lang="{lang}"' not in h:
        h = h.replace('</nav><button class="burger"', f'<a href="/{lang}{path}" hreflang="{lang}" lang="{lang}" data-lang="{lang}">{lang.upper()}</a></nav><button class="burger"', 1)
    if not INTL_LIVE[lang]:
        h = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">', "", h)
        h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,nofollow">', h, count=1)
        h = h.replace('<a class="skip" href="#main">Skip to content</a>', '<a class="skip" href="#main">Skip to content</a>'
                      f'<div class="staging" data-no-es>{REVIEW_BANNER[lang]}</div>', 1)
    return h


def it_page(h, path):
    return intl_page(h, path, "it")


def build_intl(pages, lang="it"):
    """Write the Italian (/it/) or Portuguese (/pt/) twin of every page (EU content only: the Spain-only blocks carry data-no-it,
    which the Portuguese site drops too; data-only-<lang> blocks are kept only in their own site)."""
    t = i18n.Translator(lang)
    src = {p: intl_page(h, p, lang) for p, h in pages.items()}
    paths = set(pages)
    out = {p: i18n.to_lang(h, p, paths, t, lang) for p, h in src.items()}
    if t.missing and i18n.translate_missing(t):
        t.missing = {}
        out = {p: i18n.to_lang(h, p, paths, t, lang) for p, h in src.items()}
    out = _hold_untranslated(out, src, lambda h, p: i18n.to_lang(h, p, paths, t, lang), t, lang)
    out = {p: es_breadcrumbs(h, lang) for p, h in out.items()}
    for p, h in out.items():
        d = SITE / lang / p.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(h, encoding="utf-8")
    (ROOT / "content" / f"i18n_{lang}_missing.json").write_text(json.dumps(sorted(t.missing), ensure_ascii=False, indent=0), encoding="utf-8")
    return len(out), len(t.missing)


def build_it(pages):
    return build_intl(pages, "it")


def build_ayudas(cache=None):
    """Spanish-only section /es/ayudas/ (grants for companies in Spain, from the BDNS). Reuses the Spanish header and footer."""
    ref = (SITE / "es" / "about" / "index.html").read_text(encoding="utf-8")
    head = ULANG + "".join(t for t in re.findall(r"<link\b[^>]*>", ref) if re.search(r'rel="(?:icon|preconnect|stylesheet)"', t))
    body = ref.split("<body>", 1)[1]
    header_html = body.split('<main id="main">', 1)[0]
    after = body.split("</main>", 1)[1]
    footer_html, _, tail = after.partition("</footer>")
    footer_html += "</footer>"
    tail = tail.replace("</body></html>", "").replace("</body>", "").replace("</html>", "")
    if cache is None:
        try:
            cache = ayudas.refresh()
        except Exception as e:  # noqa: BLE001
            print("ayudas: refresh failed, using cache:", e)
            cache = ayudas.load_cache()
    return ayudas.build(SITE, BASE, {"head": head, "header": header_html, "footer": footer_html, "tail": tail},
                        cache=cache, staging=STAGING, book=C.BOOK, email=C.EMAIL)


def build_agevolazioni_it(cache):
    """Italian-only section /it/agevolazioni/ (open incentives of Incentivi Italia). Reuses the Italian header and footer."""
    ref = (SITE / "it" / "about" / "index.html").read_text(encoding="utf-8")
    head = ULANG + "".join(t for t in re.findall(r"<link\b[^>]*>", ref) if re.search(r'rel="(?:icon|preconnect|stylesheet)"', t))
    body = ref.split("<body>", 1)[1]
    header_html = body.split('<main id="main">', 1)[0]
    after = body.split("</main>", 1)[1]
    footer_html, _, tail = after.partition("</footer>")
    footer_html += "</footer>"
    tail = tail.replace("</body></html>", "").replace("</body>", "").replace("</html>", "")
    return agevolazioni_it.build(SITE, BASE, {"head": head, "header": header_html, "footer": footer_html, "tail": tail},
                                 cache=cache, staging=STAGING or not IT_LIVE, book=C.BOOK, email=C.EMAIL)


def build_apoios_pt(cache):
    """Portuguese-only section /pt/apoios/ (open notices of Portugal 2030). Reuses the Portuguese header and footer."""
    ref = (SITE / "pt" / "about" / "index.html").read_text(encoding="utf-8")
    head = ULANG + "".join(t for t in re.findall(r"<link\b[^>]*>", ref) if re.search(r'rel="(?:icon|preconnect|stylesheet)"', t))
    body = ref.split("<body>", 1)[1]
    header_html = body.split('<main id="main">', 1)[0]
    after = body.split("</main>", 1)[1]
    footer_html, _, tail = after.partition("</footer>")
    footer_html += "</footer>"
    tail = tail.replace("</body></html>", "").replace("</body>", "").replace("</html>", "")
    return apoios_pt.build(SITE, BASE, {"head": head, "header": header_html, "footer": footer_html, "tail": tail},
                           cache=cache, staging=STAGING or not PT_LIVE, book=C.BOOK, email=C.EMAIL)


def _indexable(u):
    """True unless the built page says noindex (closed calls, 404 pages, staging) or is missing."""
    f = SITE / u.strip("/") / "index.html"
    if not f.exists():
        return False
    return "noindex" not in _robots(f.read_text(encoding="utf-8"))


def _robots(html):
    """Content of the robots meta tag, whatever the attribute order (the translated pages write content= first)."""
    m = re.search(r'<meta\b[^>]*\bname="robots"[^>]*>', html[:8000])
    c = re.search(r'\bcontent="([^"]*)"', m.group(0)) if m else None
    return c.group(1) if c else ""


def _set_noindex(html):
    """Replace the robots meta tag (any attribute order) with noindex,follow."""
    return re.sub(r'<meta\b[^>]*\bname="robots"[^>]*>', '<meta name="robots" content="noindex,follow">', html, count=1)


def _dedupe_titles(paths):
    """S-05: two indexable fichas with the same <title> compete with each other. Keep the one with the most text in the
    index and mark the others noindex,follow (they stay online and linked)."""
    by_title = {}
    for u in paths:
        if not _indexable(u):
            continue
        h = (SITE / u.strip("/") / "index.html").read_text(encoding="utf-8")
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        by_title.setdefault(t.group(1) if t else u, []).append((len(re.sub(r"<[^>]+>", " ", h).split()), u))
    n = 0
    for dups in by_title.values():
        for _, u in sorted(dups, reverse=True)[1:]:
            f = SITE / u.strip("/") / "index.html"
            f.write_text(_set_noindex(f.read_text(encoding="utf-8")), encoding="utf-8")
            n += 1
    if n:
        print(f"duplicate titles: {n} fichas set to noindex,follow")


def write_sitemaps(pages, ayudas_paths, apoios_paths, agev_paths):
    """SEO audit Dec 2026: one sitemap per page type (S-03), real lastmod per URL (S-02), only indexable URLs and no
    closed calls (S-06), one index with every sitemap of the network (S-04). sitemap.xml stays as a copy of
    sitemap-core.xml for a few weeks, because Search Console and IndexNow still read it."""
    import lastmod
    today = date.today().isoformat()
    langs = ("", "/es") + tuple(f"/{l}" for l, on in INTL_LIVE.items() if on)
    core = [u for u in pages if u != NOT_FOUND and _indexable(u)]
    core_all = [p + u for u in core for p in langs if _indexable(p + u)]
    for paths in (ayudas_paths, apoios_paths, agev_paths):
        _dedupe_titles(paths)
    groups = {"ayudas-es": [u for u in ayudas_paths if _indexable(u)], "apoios-pt": [u for u in apoios_paths if _indexable(u)],
              "agevolazioni-it": [u for u in agev_paths if _indexable(u)]}
    store = ROOT / "content" / "lastmod.json"
    # S-06: fichas that left the data source get their «ya no está publicada» page from retiradas.py, after this build
    lm = lastmod.update(SITE, store, core_all + [u for g in groups.values() for u in g], today)

    def alts(u):
        return (f'<xhtml:link rel="alternate" hreflang="en" href="{BASE}{u}"/><xhtml:link rel="alternate" hreflang="es" href="{BASE}/es{u}"/>'
                + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}/{l}{u}"/>' for l, on in INTL_LIVE.items() if on)
                + f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{u}"/>')

    def urlset(entries, xhtml=False):
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
                + (' xmlns:xhtml="http://www.w3.org/1999/xhtml"' if xhtml else "") + ">"
                + "".join(f"<url><loc>{BASE}{u}</loc>" + (f"<lastmod>{lm[u]}</lastmod>" if u in lm else "") + extra + "</url>" for u, extra in entries)
                + "</urlset>\n")

    written, core_set = {}, set(core_all)
    core_xml = urlset([(p + u, alts(u)) for u in core for p in langs if (p + u) in core_set], xhtml=True)
    (SITE / "sitemap-core.xml").write_text(core_xml, encoding="utf-8")
    (SITE / "sitemap.xml").write_text(core_xml, encoding="utf-8")
    written["sitemap-core.xml"] = core_all
    for name, urls in groups.items():
        if urls:
            (SITE / f"sitemap-{name}.xml").write_text(urlset([(u, "") for u in urls]), encoding="utf-8")
            written[f"sitemap-{name}.xml"] = urls
    # Project landings live in other repositories: no lastmod we could vouch for
    (SITE / "sitemap-projects.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{project_url(p)}</loc></url>" for p in C.PROJECTS if p.get("live") and not p.get("url")) + "</urlset>\n", encoding="utf-8")
    # Cross-subdomain entries are valid because the domain property ullswaterinvestments.com is verified in Search Console.
    idx = [(f"{BASE}/{n}", max(lm.get(u, "") for u in urls) or None) for n, urls in written.items()]
    idx += [(f"{BASE}/sitemap-projects.xml", None)] + [(u, None) for u in (f"{C.CALLS}/sitemap.xml", f"{C.NEWS}/sitemap.xml", f"{C.NEWS}/news-sitemap.xml",
                                                                          f"{C.EVENTS}/sitemap.xml", f"{C.TENDERS}/sitemap.xml",
                                                                          f"{C.TENDERS}/sitemap-fichas.xml")]
    (SITE / "sitemap-index.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<sitemap><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</sitemap>" for u, d in idx) + "</sitemapindex>\n", encoding="utf-8")
    print("sitemaps:", ", ".join(f"{n} {len(u)}" for n, u in written.items()),
          f"· changed today: {sum(1 for w in written.values() for u in w if lm.get(u) == today)}")


def write_llms_full(pages):
    """llms-full.txt: the readable English text of every page, so AI assistants can read the whole site in one request."""
    from bs4 import BeautifulSoup
    order = ["/", "/eu-fund-matching/", "/investment-readiness/", "/strategic-positioning/", "/tender-readiness/", "/projects/", "/about/", "/courses/"]
    paths = order + sorted(p for p in pages if p not in order and p not in ("/privacy/", "/legal/"))
    out = [f"# Ullswater Investments · EU Funding Advisors: full text of {BASE}\n",
           f"> Generated on {date.today().isoformat()}. Spanish versions of every page are under {BASE}/es/. Live EU calls: {C.CALLS}/ · News: {C.NEWS}/ · Events: {C.EVENTS}/\n"]
    for p in paths:
        if p not in pages:
            continue
        soup = BeautifulSoup(pages[p], "html.parser")
        main_ = soup.find("main")
        if not main_:
            continue
        for x in main_.select("script,style,nav,form,.chips"):
            x.decompose()
        title = soup.title.get_text(strip=True) if soup.title else p
        lines, last = [], None
        for el in main_.find_all(["h1", "h2", "h3", "p", "li", "dt", "dd", "td", "blockquote"]):
            if el.find(["p", "li", "h2", "h3"]):
                continue
            t = " ".join(el.get_text(" ", strip=True).split())
            if not t or t == last:
                continue
            last = t
            lines.append(("## " if el.name == "h1" else "### " if el.name in ("h2", "h3") else "- " if el.name in ("li", "dt", "dd", "td") else "") + t)
        out.append(f"\n---\n\n# {title}\nURL: {BASE}{p}\n\n" + "\n".join(lines) + "\n")
    (SITE / "llms-full.txt").write_text("\n".join(out), encoding="utf-8")


def main():
    global IT_TENDERS, PT_TENDERS
    live = load_live()
    IT_TENDERS = bool((live.get("tenders_it") or {}).get("total"))
    PT_TENDERS = bool((live.get("tenders_pt") or {}).get("total"))
    themes = live.get("themes", [])
    redirects = dict(REDIRECTS)
    for t in themes:
        if t.get("old"):
            redirects[t["old"]] = f"{C.CALLS}/theme/{t['slug']}/"
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "assets").mkdir(parents=True)
    (SITE / "assets" / "site.css").write_text(CSS, encoding="utf-8")
    (SITE / "assets" / "site.js").write_text(JS + "\n" + AGENDA_JS, encoding="utf-8")
    shutil.copy(ROOT / "content" / "logo.svg", SITE / "assets" / "logo.svg")
    shutil.copy(ROOT / "content" / "logo.png", SITE / "assets" / "logo.png")
    shutil.copy(ROOT / "content" / "og.png", SITE / "assets" / "og.png")
    shutil.copytree(ROOT / "content" / "img", SITE / "assets" / "img")
    shutil.copytree(ROOT / "content" / "fonts", SITE / "assets" / "fonts")
    if (ROOT / "content" / "presentaciones").exists():  # Spanish animated presentations of the projects (/presentaciones/<slug>/)
        shutil.copytree(ROOT / "content" / "presentaciones", SITE / "presentaciones")
    # Data Spaces: since 23 Nov 2026 the page lives on dataspaces.ullswaterinvestments.com (ullswater-landings, branch landing-dataspaces).
    # content/data-spaces stays here only as the editorial source of that page; /data-spaces/ and /es/data-spaces/ are redirect stubs.
    for ds_path in ("data-spaces", "es/data-spaces"):
        (SITE / ds_path).mkdir(parents=True, exist_ok=True)
        (SITE / ds_path / "index.html").write_text(redirect_stub(DATASPACES), encoding="utf-8")
    (SITE / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="#233567"/><text x="32" y="45" font-family="Arial,Helvetica,sans-serif" font-weight="700" font-size="36" text-anchor="middle" fill="#c9a646">U</text></svg>', encoding="utf-8")
    try:
        ay_cache = ayudas.refresh()
    except Exception as e:  # noqa: BLE001
        print("ayudas: refresh failed, using cache:", e)
        ay_cache = ayudas.load_cache()
    try:  # AI fichas (FAQ, suggested questions, official text for the chat) for the grants listed in content/ayudas_ia/pilot.txt
        import ayudas_ia
        ayudas_ia.update(ay_cache)
    except Exception as e:  # noqa: BLE001
        print("ayudas_ia: failed, using cached fichas:", e)
    try:
        ap_cache = apoios_pt.refresh()
    except Exception as e:  # noqa: BLE001
        print("apoios_pt: refresh failed, using cache:", e)
        ap_cache = apoios_pt.load_cache()
    live["apoios_pt"] = apoios_pt.summary(ap_cache) if ap_cache.get("items") else None
    try:  # Incentivi Italia: blocked from data centres, so the committed snapshot is the usual source (see scripts/agevolazioni_it.py)
        ag_cache = agevolazioni_it.refresh()
    except Exception as e:  # noqa: BLE001
        print("agevolazioni_it: refresh failed, using the committed snapshot:", e)
        ag_cache = agevolazioni_it.load_cache()
    live["agevolazioni_it"] = agevolazioni_it.summary(ag_cache) if ag_cache.get("items") else None
    pages = {"/": home(live, themes, ayudas.summary(ay_cache)), "/investment-readiness/": investment_readiness(themes), "/eu-fund-matching/": fund_matching(themes),
             "/strategic-positioning/": strategic_positioning(themes), "/tender-readiness/": tender_readiness(themes, live), **{f"/{k}/": programme_page(k, themes) for k in C.PROGRAMME_PAGES}, "/about/": about(themes), "/courses/": courses(themes),
             "/privacy/": privacy(themes), "/legal/": legal(themes), "/accessibility/": accessibility(themes), "/projects/": projects_page(themes)}
    pages.update(archive_pages(themes))
    if live.get("calls"):
        for path, (title, desc, body, ld) in guides.build(live["calls"], C.CALLS).items():
            pages[path] = page(path, title, desc, body, themes, "calls", ld)
    for path, html_ in pages.items():
        d = SITE / path.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html_, encoding="utf-8")
    for old, new in redirects.items():
        d = SITE / old.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(redirect_stub(new), encoding="utf-8")
    (SITE / "404.html").write_text(page("/404.html", "Page not found | Ullswater Investments", "Page not found.",
        hero("404", "Page not found", "The page you are looking for has moved or no longer exists.", actions=f'<a class="btn" href="/">Home</a><a class="btn ghost" href="{C.CALLS}/">Open EU calls</a>'), themes, bilingual=False)
        .replace("</title>", "</title><script>(function(){var m=location.pathname.match(/^\\/(es|it|pt)\\//);if(m)location.replace('/'+m[1]+'" + NOT_FOUND + "')})()</script>", 1), encoding="utf-8")
    # Audit item 17: «not found» page in every language; 404.html sends /es/, /it/ and /pt/ addresses to it (kept out of the sitemap)
    pages[NOT_FOUND] = page(NOT_FOUND, "Page not found | Ullswater Investments", "Page not found.", hero("404", "Page not found",
        "The page you are looking for has moved or no longer exists.", actions=f'<a class="btn" href="/">Home</a><a class="btn ghost" href="{C.CALLS}/">Open EU calls</a>'),
        themes).replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex,follow">')
    (SITE / NOT_FOUND.strip("/")).mkdir(exist_ok=True)  # the English one too: the other three link to it (language switch and hreflang)
    (SITE / NOT_FOUND.strip("/") / "index.html").write_text(pages[NOT_FOUND], encoding="utf-8")
    es_count, missing = build_es(pages, live)
    it_count, it_missing = build_it(pages)
    pt_count, pt_missing = build_intl(pages, "pt")
    print("shell.json for the subdomains:", shell.write_shell(SITE, BASE, CSS, JS), "bytes")
    localize_404()
    today = date.today().isoformat()
    ayudas_paths = build_ayudas(ay_cache)
    apoios_paths = build_apoios_pt(ap_cache) if ap_cache.get("items") else []
    agev_paths = build_agevolazioni_it(ag_cache) if ag_cache.get("items") else []

    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "data" / "projects.json").write_text(json.dumps({"updated": today, "projects": [
        {**{k: p[k] for k in ("slug", "acronym", "title", "programme", "challenge", "status", "group", "role", "pitch", "contribution")},
         "open_to_new_partners": p["status"] != "funded", "facts": [{"value": v, "label": k} for v, k in p["facts"]], "url": project_url(p) if p.get("live") else BASE + project_url(p)} for p in C.PROJECTS]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    (SITE / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if STAGING else ROBOTS, encoding="utf-8")
    (SITE / "llms.txt").write_text(f"""# Ullswater Investments · EU Funding Advisors

> European funding advisory firm (Ullswater Investments S.L.) with offices in Madrid (Calle Ramírez de Arellano 17, 28043 Madrid) and Brussels (Square de Meeûs 37, 1000 Brussels, European Quarter). We match projects with EU grants, EIB loans and EIF-backed venture capital, build consortia and write Horizon Europe, EIC and Digital Europe proposals.

## Services
- [Investment Readiness]({BASE}/investment-readiness/)
- [EU Fund Matching]({BASE}/eu-fund-matching/)
- [Strategic Positioning]({BASE}/strategic-positioning/)
- [Tender Readiness]({BASE}/tender-readiness/): bid support for EU and national public tenders · [Open tenders]({C.TENDERS}/) · [Public tenders in Spain]({C.TENDERS}/es/espana/)
- [Tenders read in full by Ullswater (Spanish)]({C.TENDERS}/es/espana/fichas/): factsheet of every document of the tender (citing document and page), PDF and a free «can you win it?» diagnosis · [Text of every factsheet]({C.TENDERS}/llms-full.txt)
- [Executive Programme in EU Funding for Defence and Dual-Use]({BASE}/courses/)
- [About and company facts]({BASE}/about/)

## European projects
- [Our participation in European projects]({BASE}/projects/) · [JSON]({BASE}/data/projects.json)
""" + "".join(f"- {p['acronym']}: {p['title']} ({p['programme']}); our role: {p['role']}" + (f" · {project_url(p)}" if p.get("live") else "") + "\n" for p in C.PROJECTS) + f"""
## Guides (data-driven, updated daily)
- [EU funding guides index]({BASE}/guides/): Horizon Europe clusters 1–6, EU Missions, EIC, MSCA/ERC, Digital Europe, European Defence Fund, cascade funding

## Full text
- [llms-full.txt]({BASE}/llms-full.txt): the full English text of every page of this site in one file

## Spanish version
- Every page is also available in Spanish under {BASE}/es/ (e.g. [Proyectos europeos]({BASE}/es/projects/)), linked with hreflang.
{f"- Every page is also available in Italian under {BASE}/it/ (EU funding and tenders), linked with hreflang." + chr(10) if IT_LIVE else ""}{f"- Every page is also available in Portuguese (Portugal) under {BASE}/pt/ (EU funding, tenders and Interreg Spain-Portugal), linked with hreflang." + chr(10) if PT_LIVE else ""}
## Grants in Spain (Spanish only, updated daily)
- [Ayudas y subvenciones para empresas en España]({BASE}/es/ayudas/): open State and regional calls for companies from the Base de Datos Nacional de Subvenciones, with one page per region and per call · [JSON]({BASE}/es/ayudas/ayudas.json)

{f"## Grants in Italy (Italian only){chr(10)}- [Agevolazioni e incentivi per le imprese in Italia]({BASE}/it/agevolazioni/): open incentives of the national catalogue Incentivi Italia (State, regions, chambers of commerce), one page per region and per incentive · [JSON]({BASE}/it/agevolazioni/agevolazioni.json){chr(10)}{chr(10)}" if IT_LIVE else ""}{f"## Grants in Portugal (Portuguese only, updated daily){chr(10)}- [Apoios e fundos europeus em Portugal]({BASE}/pt/apoios/): open notices of Portugal 2030 (thematic, regional and Mar 2030 programmes) with one page per notice · [JSON]({BASE}/pt/apoios/apoios.json){chr(10)}{chr(10)}" if PT_LIVE else ""}## Live data
- [Open EU funding calls, updated daily]({C.CALLS}/) · [JSON]({C.CALLS}/data/calls.json)
- [EU Funding News]({C.NEWS}/) · [RSS]({C.NEWS}/feed.xml)
- [EU Funding Events]({C.EVENTS}/)
""", encoding="utf-8")
    write_llms_full({k: v for k, v in pages.items() if k != NOT_FOUND})
    # Audit Dec 2026, item 16: the news archive index (all languages) redirects to EU Funding News.
    for arch_path in ("news/archive", "es/news/archive", "it/news/archive", "pt/news/archive"):
        (SITE / arch_path).mkdir(parents=True, exist_ok=True)
        (SITE / arch_path / "index.html").write_text(redirect_stub(C.NEWS + "/"), encoding="utf-8")
    redirects["/news/archive"] = C.NEWS + "/"
    (SITE / "CNAME").write_text("new.ullswaterinvestments.com\n" if STAGING else "www.ullswaterinvestments.com\n", encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    key = (ROOT / "content" / "indexnow_key.txt").read_text().strip()
    (SITE / f"{key}.txt").write_text(key, encoding="utf-8")
    print(f"Italian site: {it_count} pages, {it_missing} texts still in English, live={IT_LIVE}")
    print(f"Portuguese site: {pt_count} pages, {pt_missing} texts still in English, live={PT_LIVE}")
    print("titles and descriptions shortened:", trim_meta(SITE))
    print("repeated titles made unique:", unique_titles(SITE))
    print("booking links marked (opens in a new tab):", mark_booking_links(SITE))
    print("pages with real-user measurement (rum.js):", add_rum(SITE))
    # Sitemaps after the last HTML rewrite, so the lastmod fingerprints see the final pages (S-02, S-03, S-06)
    write_sitemaps(pages, ayudas_paths, apoios_paths if PT_LIVE else [], agev_paths if IT_LIVE else [])
    # S-08: every redirect stub in the site (also those written outside `redirects`, e.g. /data-spaces/ or the news
    # archives) goes into redirects.csv, the single list loaded into Cloudflare Bulk Redirects
    for f in SITE.rglob("index.html"):
        h = f.read_text(encoding="utf-8")[:1500]
        m = re.search(r'<meta http-equiv="refresh" content="0;url=([^"]+)">', h)
        if m:
            old_path = "/" + f.parent.relative_to(SITE).as_posix().strip("/")
            redirects.setdefault(old_path, _html.unescape(m.group(1)))
    with open(ROOT / "redirects.csv", "w", encoding="utf-8") as f:
        f.write("source,target,status\n")
        for old, new in sorted(redirects.items()):
            f.write(f"www.ullswaterinvestments.com{old},{new if new.startswith('http') else BASE + new},301\n")
    # Private, unlisted pages (noindex, not in the sitemap, not translated, not in llms.txt), copied as they are to /privado/.
    # Their source is NOT in this public repo (weekly audit A10-6, Dec 2026): it lives in the private repo
    # ullswater-privado, which the build workflow checks out into content/privado (git-ignored) with the PRIVADO_TOKEN secret.
    if (ROOT / "content" / "privado").exists():
        shutil.copytree(ROOT / "content" / "privado", SITE / "privado", ignore=shutil.ignore_patterns(".git", ".github", "README.md"))
    print(f"Built {len(pages)} pages + {es_count} Spanish pages ({missing} texts still in English) and {len(redirects)} redirects (staging={STAGING})")


if __name__ == "__main__":
    main()
