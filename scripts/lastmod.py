"""Real <lastmod> per URL for the sitemaps (SEO audit Dec 2026, S-02).

Every build rewrites every page, so the build date says nothing to Google. Instead, each page gets a fingerprint of
its meaningful content (title + visible text and links of <main>), with what changes every day without a real
change removed: «updated on <date>» notes in any language, countdowns («quedan 12 días», «mancano 3 giorni»…), inline scripts.
The date in content/lastmod.json only moves when the fingerprint moves. The workflow commits that file with the
other caches, so the dates survive between builds.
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
        rec["seen"] = today
        db[u] = rec
    store.write_text(json.dumps(db, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace('},"', '},\n"'), encoding="utf-8")
    return {u: v["d"] for u, v in db.items()}

