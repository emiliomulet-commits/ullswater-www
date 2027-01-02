"""Real <lastmod> per URL for the sitemaps (SEO audit Dec 2026, S-02).

Every build rewrites every page, so the build date says nothing to Google. Instead, each page gets a fingerprint of
its meaningful content (title + visible text and links of <main>), with what changes every day without a real
change removed: «updated on <date>» notes in any language, countdowns («quedan 12 días», «mancano 3 giorni»…), inline scripts.
The date in content/lastmod.json only moves when the fingerprint moves. The workflow commits that file with the
other caches, so the dates survive between builds.

Each record also keeps the page's parent (the last breadcrumb link before the page itself), so a programmatic page
that disappears can be redirected to its region or section page (S-06).
"""
import hashlib
import json
import re
from datetime import date
from pathlib import Path

# Dates that only say when the page was built or reviewed: «Datos actualizados el 9 dic 2026», «Guide · updated 9 Dec 2026»,
# «Last reviewed: 9 Dec 2026», «Última actualización: …», «A 9 dic 2026, 3 están abiertas», «As of 9 Dec 2026»…
_DATE = r"\d{1,2}(?:\s+de)?\s+\w+\.?(?:\s+de)?\s+\d{4}"
UPDATED = re.compile(r"\b(?:actualizad[oa]s?|aggiornat[oaie]|atualizad[oa]s?|updated|reviewed|revisión|revisione|revisão|actualización|aggiornamento|atualização)\b:?\s*(?:el|al|a|em|on)?\s*" + _DATE
                     + r"|\b(?:as of|a|al|em|à data de)\s+" + _DATE + r",", re.I)
COUNTDOWN = re.compile(r"\b\d+\s*(?:days?|días?|dias?|giorni|giorno)\b|\b(?:quedan|faltam|mancano|hoy|mañana|today|tomorrow|oggi|domani|hoje|amanhã)\b", re.I)


def fingerprint(html):
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    m = re.search(r"<main\b[^>]*>(.*)</main>", html, re.S)
    body = m.group(1) if m else html
    body = re.sub(r"<(script|style|template)\b.*?</\1>", " ", body, flags=re.S)
    links = " ".join(re.findall(r'href="([^"#?]+)', body))
    return hashlib.sha256(((t.group(1) if t else "") + "\n" + normalize(body) + "\n" + links).encode("utf-8")).hexdigest()[:16]


def normalize(body):
    """Visible text of an HTML fragment without the build/review dates and countdowns."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    text = UPDATED.sub(" ", text)
    text = COUNTDOWN.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def parent_of(html, url):
    """Last breadcrumb item before the page itself (JSON-LD BreadcrumbList), as a site path."""
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        items = re.findall(r'"@type": ?"ListItem", ?"position": ?\d+, ?"name": ?"(?:[^"\\]|\\.)*", ?"item": ?"https?://[^/"]+(/[^"]*)"', blk)
        items = [i for i in items if i != url]
        if items:
            return items[-1]
    return None


def update(site: Path, store: Path, urls, today=None):
    """Fingerprint every URL in `urls` (site paths like /es/ayudas/), refresh the store and return {url: date}."""
    today = today or date.today().isoformat()
    db = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    for u in urls:
        f = site / u.strip("/") / "index.html"
        if not f.exists():
            continue
        html = f.read_text(encoding="utf-8")
        h = fingerprint(html)
        rec = db.get(u) or {}
        if rec.get("h") != h:
            rec = {"h": h, "d": today}
        par = parent_of(html, u)
        if par:
            rec["p"] = par
        rec["seen"] = today
        db[u] = rec
    store.write_text(json.dumps(db, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace('},"', '},\n"'), encoding="utf-8")
    return {u: v["d"] for u, v in db.items()}


def gone(store: Path, prefixes, today=None, keep_days=365):
    """Programmatic pages (under `prefixes`) that were built before but not in this build: {url: parent}.
    Kept for `keep_days` after they were last seen, so the redirect stubs do not pile up forever."""
    today = date.fromisoformat(today or date.today().isoformat())
    db = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    out = {}
    for u, rec in db.items():
        seen = rec.get("seen")
        if not seen or not u.startswith(tuple(prefixes)) or seen == today.isoformat() or not rec.get("p"):
            continue
        if (today - date.fromisoformat(seen)).days <= keep_days:
            out[u] = rec["p"]
    return out
