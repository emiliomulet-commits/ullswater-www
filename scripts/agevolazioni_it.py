"""Agevolazioni in Italia: Italian-only section /it/agevolazioni/ built from «Incentivi Italia» (MIMIT open data).

Source: the daily open-data file of the national catalogue of incentives, incentivi.gov.it / incentivitalia.gov.it
(OpenData_Incentivi.json, about 6,000 measures from the State, the regions, the autonomous provinces, chambers of commerce and other
bodies). Every build:
1. Tries to download the file. The Italian public sites block data-centre traffic, so in GitHub Actions this usually fails and the
   committed snapshot content/agevolazioni_it_cache.json is used. The snapshot is refreshed every day from a computer in Spain by
   scripts/refrescar_italia.py, or by hand from a downloaded file with:
       python scripts/agevolazioni_it.py path/to/OpenData_Incentivi.json
2. Keeps the open and scheduled incentives, and closed ones for 90 days after their deadline so their pages do not vanish.
3. Writes /it/agevolazioni/ (search page), one page per region (/it/agevolazioni/<regione>/), one page per incentive
   (/it/agevolazioni/incentivo/<id>-<slug>/, schema.org MonetaryGrant) and /it/agevolazioni/agevolazioni.json (read by the AI assistant).

Same layout and logic as /pt/apoios/ (scripts/apoios_pt.py) and /es/ayudas/. The texts of each incentive are the official ones
of the catalogue (Italian), shown with their source.
"""
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "content" / "agevolazioni_it_cache.json"
URLS = ["https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json",
        "https://www.incentivi.gov.it/open-data/incentivi/OpenData_Incentivi.json"]
CATALOGO = "https://www.incentivi.gov.it/"
UA = {"User-Agent": "Mozilla/5.0 (compatible; UllswaterInvestments-AgevolazioniItalia/1.0; +https://www.ullswaterinvestments.com/it/agevolazioni/)"}
KEEP_CLOSED_DAYS = 90
MIN_RECORDS = 3000  # the official file has more than 5,000: fewer means a broken or partial download
ALL = "Tutta Italia"
REGIONS = ["Abruzzo", "Basilicata", "Calabria", "Campania", "Emilia-Romagna", "Friuli-Venezia Giulia", "Lazio", "Liguria", "Lombardia", "Marche",
           "Molise", "Piemonte", "Puglia", "Sardegna", "Sicilia", "Toscana", "Trentino-Alto Adige", "Umbria", "Valle d'Aosta", "Veneto"]
REG_NAME = {"Trentino-Alto Adige/Südtirol": "Trentino-Alto Adige", "Valle d'Aosta/Vallée d'Aoste": "Valle d'Aosta"}
COMPANY = re.compile(r"Impresa|Professionista|Consorzio|Rete d'impresa|Cooperative", re.I)
FORMA_SHORT = {"Contributo/Fondo perduto": "Fondo perduto", "Prestito/Anticipo rimborsabile": "Prestito agevolato", "Interventi a garanzia": "Garanzia",
               "Capitale di rischio": "Capitale di rischio", "Agevolazione fiscale": "Agevolazione fiscale",
               "Riduzione dei contributi di previdenza sociale": "Sgravio contributivo"}
SECTIONS = ("Cos'è", "A chi si rivolge", "Cosa prevede")
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


def slug(s):
    s = unicodedata.normalize("NFD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def L(v):
    if v is None:
        return []
    out = v if isinstance(v, list) else [v]
    return [str(x).strip() for x in out if str(x or "").strip()]


def num(v):
    try:
        n = float(v)
        return n if n > 0 else None
    except (TypeError, ValueError):
        return None


def reduce(x):
    regs = [REG_NAME.get(r, r) for r in L(x.get("Regioni")) if r != "Estero"]
    return {
        "id": str(x.get("idBando") or x.get("ID_Incentivo")), "titolo": " ".join(str(x.get("Titolo") or "").split()),
        "descrizione": str(x.get("Descrizione") or "").strip(), "ente": " ".join(str(x.get("Soggetto_Concedente") or "").split()),
        "amministrazione": " ".join(str(x.get("Amministrazione_responsabile") or "").split()),
        "apertura": (x.get("Data_apertura") or "")[:10] or None, "chiusura": (x.get("Data_chiusura") or "")[:10] or None,
        "note_date": str(x.get("Note_di_apertura_chiusura") or "").strip(),
        "regioni": sorted(set(regs)), "ambito": [a for a in L(x.get("Ambito_territoriale")) if a != "Non applicabile"],
        "forme": L(x.get("Forma_agevolazione")), "dimensioni": L(x.get("Dimensione_beneficiari")), "soggetti": L(x.get("Tipologia_Soggetto")),
        "settori": L(x.get("Settore_Attivita")), "costi": L(x.get("Costi_Ammessi")), "obiettivi": L(x.get("Obiettivo_Finalita")),
        "ateco": str(x.get("Codici_ATECO") or "").strip(), "stanziamento": num(x.get("Stanziamento_incentivo")),
        "spesa_min": num(x.get("Spesa_Ammessa_Min")), "spesa_max": num(x.get("Spesa_Ammessa_Max")),
        "agev_min": num(x.get("Agevolazione_Concedibile_Min")), "agev_max": num(x.get("Agevolazione_Concedibile_Max")),
        "link": (str(x.get("Link_istituzionale") or "").strip() or None), "link_domande": (str(x.get("Link_piattaforma_domande") or "").strip() or None),
        "norma": " ".join(str(x.get("Base_normativa_primaria") or "").split()),
    }


def load_cache():
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"updated": None, "items": {}}


def from_records(records, today=None, updated=None):
    """Merge the official records into the cache (open, scheduled and recently closed incentives) and save it."""
    if not isinstance(records, list) or len(records) < MIN_RECORDS:
        raise ValueError(f"the official file looks incomplete ({len(records) if isinstance(records, list) else type(records).__name__} records)")
    today = (today or date.today()).isoformat()
    lim = (date.fromisoformat(today) - timedelta(days=KEEP_CLOSED_DAYS)).isoformat()
    cache = load_cache()
    items = {}
    for x in records:
        y = reduce(x)
        if not y["id"] or not y["titolo"]:
            continue
        if y["chiusura"] and y["chiusura"] < lim:
            continue
        items[y["id"]] = y
    for k, y in (cache.get("items") or {}).items():  # incentives that left the file: keep while recently closed
        if k not in items and (y.get("chiusura") or "0000") >= lim:
            y.setdefault("chiusura", today)
            items[k] = y
    cache = {"updated": updated or today, "source": CATALOGO, "items": items}
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print(f"agevolazioni_it: {len(items)} incentives in cache (open, scheduled or closed in the last {KEEP_CLOSED_DAYS} days)")
    return cache


def refresh(today=None):
    last = None
    for u in URLS:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45) as r:
                return from_records(json.loads(r.read().decode("utf-8-sig")), today)
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Incentivi Italia not reachable from here ({last})")


def region(v):
    r = v["regioni"]
    if not r or len(r) >= 19:
        return ALL
    return r[0] if len(r) == 1 else "Più regioni"


def per_imprese(v):
    return any(COMPANY.search(s) for s in v["soggetti"]) or not v["soggetti"]


def status(v, today):
    if v.get("chiusura") and v["chiusura"] < today:
        return "chiuso"
    if v.get("apertura") and v["apertura"] > today:
        return "in arrivo"
    return "aperto"


def view(x, today):
    v = {k: x[k] for k in ("id", "titolo", "ente", "apertura", "chiusura", "regioni", "forme", "dimensioni", "stanziamento", "agev_max", "settori", "obiettivi")}
    v.update({"regione": region(x), "imprese": per_imprese(x), "stato": status(x, today),
              "url": f"/it/agevolazioni/incentivo/{slug(x['id']) if x['id'].lstrip('-') == x['id'] else 'n' + slug(x['id'])}-{slug(x['titolo'])[:70].strip('-')}/"})
    return v


def eur(n):
    if not n:
        return "Non indicato"
    if n >= 1e6:
        return f"{n / 1e6:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".").replace(",0", "") + " M€"
    if n >= 1e3:
        return f"{round(n / 1e3):,}".replace(",", ".") + " mila €"
    return f"{round(n):,} €".replace(",", ".")


def fdate(iso):
    if not iso:
        return "Senza data"
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {MESI[int(m) - 1]} {y}"


def days_left(iso, today):
    return (date.fromisoformat(iso[:10]) - date.fromisoformat(today)).days


def summary(cache=None, today=None):
    today = (today or date.today()).isoformat()
    cache = cache or load_cache()
    vs = [view(x, today) for x in (cache.get("items") or {}).values()]
    op = [v for v in vs if v["stato"] == "aperto"]
    lim = (date.fromisoformat(today) + timedelta(days=30)).isoformat()
    return {"updated": cache.get("updated") or today, "open": len(op), "soon": sum(1 for v in vs if v["stato"] == "in arrivo"),
            "companies": sum(1 for v in op if v["imprese"]), "national": sum(1 for v in op if v["regione"] == ALL),
            "grants": sum(1 for v in op if "Contributo/Fondo perduto" in v["forme"]),
            "closing30": sum(1 for v in op if v["chiusura"] and today <= v["chiusura"] <= lim)}


CSS = """.ag-hero{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);color:#fff}.ag-hero .wrap{padding:44px 22px 40px}
.ag-hero h1{font-size:42px;line-height:1.08;margin:0 0 12px;color:#fff}.ag-hero .lead{font-size:18px;margin:0 0 18px;max-width:72ch}
.ag-stats{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 0;padding:0;list-style:none}.ag-stats li{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:12px;padding:10px 14px;color:#d5dcef;font-size:14px}
.ag-stats b{display:block;font-size:26px;color:var(--gold);line-height:1.1}
.ag .wrap.body{padding-top:30px;padding-bottom:20px}
.ag select,.ag input[type=search]{font:inherit;font-size:16px;min-height:44px;border-radius:9px;border:1px solid var(--line);padding:8px 12px;background:#fff;color:var(--ink);width:100%}
.ag select:focus-visible,.ag input:focus-visible,.ag button:focus-visible,.ag a:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.ag-f{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;align-items:end}.ag-f label{display:grid;gap:4px;font-size:14px;color:var(--muted)}
.ag-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:24px 0 12px}.ag-bar h2{margin:0;font-size:24px}
.ag-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:14px}
.ag-c{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:9px}.ag-c:hover{border-color:var(--gold)}
.ag-c h3{margin:0;font-size:17px;line-height:1.3}.ag-c h3 a{color:var(--navy);text-decoration:none}.ag-c h3 a:hover{text-decoration:underline}
.ag-m{font-size:14px;color:var(--muted)}.ag-tags{display:flex;flex-wrap:wrap;gap:6px}
.ag-tag{font-size:12.5px;border-radius:999px;padding:2px 10px;background:#f1f3f7;color:var(--ink)}.ag-tag.fp{background:#eef1fa;color:var(--navy);font-weight:700}.ag-tag.co{background:#fbf6e6;color:#7a5b00;font-weight:700}
.ag-fx{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;border-top:1px solid var(--line);padding-top:9px}
.ag-fx div{font-size:13px;color:var(--muted)}.ag-fx b{display:block;font-size:15px;color:var(--ink)}.ag-urg{color:#b42318!important}
.ag-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}.ag-b{display:inline-flex;align-items:center;min-height:40px;padding:6px 12px;border-radius:8px;border:1px solid var(--line);text-decoration:none;font-size:14px;font-weight:600;color:var(--navy);background:#fff;font-family:inherit;cursor:pointer}
.ag-b.p{background:var(--navy);color:#fff;border-color:var(--navy)}.ag-b.p:hover{background:var(--navy2);color:#fff}
.ag-empty{padding:28px;border:1px dashed var(--line);border-radius:12px;text-align:center;color:var(--muted)}.ag-more{display:flex;justify-content:center;margin-top:18px}
.ag-src{font-size:13.5px;color:var(--muted);margin-top:26px;max-width:90ch}
.ag-regs{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0}.ag-regs a{display:inline-flex;gap:6px;align-items:center;border:1px solid var(--line);border-radius:999px;padding:5px 12px;text-decoration:none;color:var(--navy);font-size:14px;background:#fff}
.ag-regs a span{font-weight:700;color:var(--gold2)}.ag-regs a[aria-current]{background:var(--navy);color:#fff;border-color:var(--navy)}.ag-regs a[aria-current] span{color:var(--gold)}
.ag-doc{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:32px;align-items:start}.ag-doc h2{font-size:24px;margin:26px 0 10px}.ag-doc p{max-width:75ch}
.ag-kv{width:100%;border-collapse:collapse;font-size:15px;table-layout:fixed;overflow-wrap:anywhere}.ag-kv th{text-align:left;font-weight:600;color:var(--muted);padding:9px 12px 9px 0;vertical-align:top;width:36%;border-bottom:1px solid var(--line)}.ag-kv td{padding:9px 0;border-bottom:1px solid var(--line)}
.ag-side{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:18px;display:grid;gap:10px;position:sticky;top:86px}
.ag-side .big{font-size:28px;font-weight:800;color:var(--navy);line-height:1.1}.ag-closed{background:#fdecea;color:#8a1c13;border-radius:8px;padding:10px 12px;font-weight:600}
.ag-soon{background:#eef1fa;color:var(--navy);border-radius:8px;padding:10px 12px;font-weight:600}
.ag-ask{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.ag-ask button{font:inherit;font-size:14.5px;text-align:left;background:#f4f6fb;color:var(--navy);border:1px solid #d7dbe6;border-radius:999px;padding:8px 14px;min-height:40px;cursor:pointer}
.ag-ask button:hover{border-color:var(--navy)}
@media(max-width:900px){.ag-doc{grid-template-columns:minmax(0,1fr)}.ag-side{position:static}.ag-hero h1{font-size:32px}}
@media(max-width:600px){.ag-fx{grid-template-columns:repeat(2,minmax(0,1fr))}.ag-kv th{width:44%}}"""


def scadenza(v, today):
    if v["stato"] == "in arrivo":
        return f'<b>Apre il {fdate(v["apertura"])}</b>In arrivo'
    if not v["chiusura"]:
        return "<b>Aperto</b>A sportello / senza scadenza"
    d = days_left(v["chiusura"], today)
    if d < 0:
        return f"<b>Chiuso</b>{fdate(v['chiusura'])}"
    return f'<b class="{"ag-urg" if d <= 15 else ""}">{"Chiude oggi" if d == 0 else "Chiude domani" if d == 1 else f"Mancano {d} giorni"}</b>{fdate(v["chiusura"])}'


def tags_html(v):
    t = "".join(f'<span class="ag-tag{" fp" if f == "Contributo/Fondo perduto" else ""}">{escape(FORMA_SHORT.get(f, f))}</span>' for f in v["forme"][:3])
    return t + ('<span class="ag-tag co">Per imprese</span>' if v["imprese"] else "")


def card_html(v, today):
    return (f'<article class="ag-c"><h3><a href="{v["url"]}">{escape(v["titolo"])}</a></h3>'
            f'<div class="ag-m">{escape(v["ente"] or "—")} · {escape(v["regione"])}</div><div class="ag-tags">{tags_html(v)}</div>'
            f'<div class="ag-fx"><div>{scadenza(v, today)}</div><div><b>{eur(v["stanziamento"])}</b>Stanziamento</div><div><b>{eur(v["agev_max"])}</b>Agevolazione max</div></div>'
            f'<div class="ag-links"><a class="ag-b" href="{v["url"]}">Vedi la scheda</a></div></article>')


def grant_ld(v, x, base):
    ld = {"@context": "https://schema.org", "@type": "MonetaryGrant", "@id": base + v["url"] + "#grant", "name": v["titolo"], "identifier": v["id"],
          "url": base + v["url"], "sameAs": x.get("link") or CATALOGO, "funder": {"@type": "GovernmentOrganization", "name": v["ente"] or x.get("amministrazione") or "Italia"},
          "areaServed": {"@type": "Place", "name": "Italia" if v["regione"] in (ALL, "Più regioni") else v["regione"] + ", Italia"}, "inLanguage": "it-IT"}
    if v["stanziamento"]:
        ld["amount"] = {"@type": "MonetaryAmount", "currency": "EUR", "value": v["stanziamento"]}
    if v["apertura"]:
        ld["startDate"] = v["apertura"]
    if v["chiusura"]:
        ld["endDate"] = v["chiusura"]
    return ld


def sections(text):
    """Split the official description into its three headed parts (Cos'è / A chi si rivolge / Cosa prevede)."""
    pat = "|".join(re.escape(s) for s in SECTIONS)
    parts = re.split(rf"(?:^|(?<=[\s.;:!?»”)]))({pat})\s+", text)
    out, head = [], None
    if parts and parts[0].strip():
        out.append((None, parts[0].strip()))
    for p in parts[1:]:
        if p in SECTIONS:
            head = p
        elif p.strip():
            out.append((head, p.strip()))
    return out or [(None, text)]


def build(site_dir, base, chrome, today=None, cache=None, staging=False, book="", email=""):
    """Write every /it/agevolazioni/ page. chrome = {"head", "header", "footer", "tail"} taken from an /it/ page. Returns the list of paths."""
    today = (today or date.today()).isoformat()
    cache = cache or load_cache()
    items = cache.get("items") or {}
    allv = [view(x, today) for x in items.values()]
    live = [v for v in allv if v["stato"] != "chiuso"]
    live.sort(key=lambda v: (v["stato"] == "in arrivo", v["chiusura"] or "9999", v["titolo"]))
    updated = cache.get("updated") or today
    paths = []
    robots = '<meta name="robots" content="noindex,nofollow">' if staging else '<meta name="robots" content="index,follow,max-image-preview:large">'
    org_ld = {"@type": "ProfessionalService", "@id": base + "/#org", "name": "Ullswater Investments", "url": base + "/"}

    def bc(its):
        return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": base + u} for i, (n, u) in enumerate(its)]}

    def doc(path, title, desc, body, lds, extra="", noindex=False):
        hdr = chrome["header"].replace(' aria-current="page"', "")
        sw = ('<nav class="lang" aria-label="Lingua"><a href="/" hreflang="en" lang="en" data-lang="en">EN</a><a href="/es/" hreflang="es" lang="es" data-lang="es">ES</a>'
              f'<a href="{path}" hreflang="it" lang="it" data-lang="it" aria-current="true">IT</a>'
              + ('<a href="/pt/" hreflang="pt" lang="pt" data-lang="pt">PT</a>' if 'data-lang="pt"' in hdr else "") + '</nav>')
        hdr = re.sub(r'<nav[^>]*class="lang"[^>]*>.*?</nav>', sw, hdr, count=1, flags=re.S)
        ld = {"@context": "https://schema.org", "@graph": [org_ld] + lds}
        html = f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{base}{path}"><link rel="alternate" hreflang="it" href="{base}{path}">{robots if staging or not noindex else '<meta name="robots" content="noindex,follow">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Ullswater Investments · EU Funding Advisors"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{base}{path}"><meta property="og:locale" content="it_IT"><meta property="og:image" content="{base}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
{chrome["head"]}<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>{extra}</head><body>
{hdr}<main id="main" class="ag">{body}</main>{chrome["footer"]}{chrome["tail"]}</body></html>"""
        d = site_dir / path.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html, encoding="utf-8")
        paths.append(path)

    src_note = (f'<p class="ag-src">Fonte: catalogo nazionale degli incentivi «Incentivi Italia» del Ministero delle Imprese e del Made in Italy '
                f'(<a href="{CATALOGO}" target="_blank" rel="noopener">incentivi.gov.it</a>, open data), che raccoglie le misure dello Stato, delle Regioni, '
                f'delle Province autonome, delle Camere di commercio e di altri enti. Aggiornato al {fdate(updated)}. I testi delle schede sono quelli ufficiali del catalogo; '
                f'verifichi sempre requisiti e scadenze nel bando ufficiale prima di presentare domanda.</p>')
    help_band = (f'<section class="band alt"><div class="wrap"><div class="cta"><div><h2>Vuole sapere quale agevolazione fa per il suo progetto?</h2>'
                 f'<p>Analizziamo il suo caso, combiniamo incentivi italiani e programmi europei e prepariamo la domanda.</p></div><div class="actions" style="margin:0">'
                 f'<a class="btn" href="{book}" target="_blank" rel="noopener">Prenota una riunione</a><a class="btn ghost" style="white-space:normal;overflow-wrap:anywhere" href="mailto:{email}?subject=Agevolazioni%20in%20Italia">{email}</a></div></div></div></section>')
    tail_js = ("<script>(function(){function go(q){q=(q||'').trim();if(!q)return;if(window.UAA&&window.UAA.ask)window.UAA.ask(q);else(window.UAA_Q=window.UAA_Q||[]).push(q)}"
               "document.querySelectorAll('[data-uaa-q]').forEach(function(b){b.addEventListener('click',function(){go(b.getAttribute('data-uaa-q'))})})})()</script>")
    keys = ("id", "titolo", "ente", "regione", "regioni", "forme", "dimensioni", "imprese", "stanziamento", "agev_max", "apertura", "chiusura", "stato", "obiettivi", "url")
    s = summary(cache, date.fromisoformat(today))
    op = [v for v in live if v["stato"] == "aperto"]
    counts = {r: sum(1 for v in op if r in v["regioni"] or v["regione"] == ALL) for r in REGIONS}
    forme = sorted({f for v in live for f in v["forme"]})
    obiettivi = sorted({o for v in live for o in v["obiettivi"]})

    # S-05: a scheda is indexable only if it is open or scheduled, names the body that runs it and has its own text
    import hubs

    def indexable(v):
        return v["stato"] != "chiuso" and bool(v["ente"]) and len((items[v["id"]].get("descrizione") or "").split()) >= hubs.MIN_WORDS
    idx = sorted((v for v in allv if indexable(v)), key=lambda v: (v["chiusura"] or "9999", v["titolo"]))

    def li(v):
        return (v["url"], v["titolo"], f'{v["ente"] or ""} · ' + (f'scade il {fdate(v["chiusura"])}' if v["chiusura"] else "a sportello"))
    print(f"agevolazioni_it: {len(idx)} of {len(live)} open or scheduled schede indexable")

    def regs_nav(cur=""):
        return ('<nav class="ag-regs" aria-label="Agevolazioni per regione">' + "".join(
            f'<a href="/it/agevolazioni/{slug(r)}/"{" aria-current=page" if r == cur else ""}>{escape(r)}<span>{counts[r]}</span></a>' for r in REGIONS) + "</nav>")

    def search_page(path, reg, h1, lead, crumbs, title, desc):
        lv = [v for v in live if not reg or reg in v["regioni"] or v["regione"] == ALL]
        o = [v for v in lv if v["stato"] == "aperto"]
        data = json.dumps([{k: v[k] for k in keys} for v in lv], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        sug = ["Quali agevolazioni a fondo perduto sono aperte per le PMI?", "Quali incentivi ci sono per la digitalizzazione?",
               f"Quali agevolazioni ci sono per le imprese in {reg}?" if reg else "Come funziona il catalogo Incentivi Italia?"]
        ctx = '<script type="application/json" id="uaa-ctx">' + json.dumps({"sugerite": sug, "suggested": sug}, ensure_ascii=False) + "</script>"
        reg_opts = "".join(f"<option{' selected' if r == reg else ''}>{escape(r)}</option>" for r in REGIONS)
        full = hubs.paginate(doc, path, h1, [li(v) for v in idx if not reg or v["regione"] == reg], "it", "ag-hero", crumbs)  # S-07
        body = f"""<section class="ag-hero"><div class="wrap"><div class="crumbs">{crumbs}</div>
<h1>{escape(h1)}</h1><p class="lead">{lead}</p>
<ul class="ag-stats"><li><b>{len(o)}</b>agevolazioni aperte</li><li><b>{sum(1 for v in o if v["imprese"])}</b>per imprese</li><li><b>{sum(1 for v in o if "Contributo/Fondo perduto" in v["forme"])}</b>a fondo perduto</li><li><b>{sum(1 for v in o if not v["chiusura"])}</b>a sportello</li><li><b>{sum(1 for v in lv if v["stato"] == "in arrivo")}</b>in arrivo</li></ul>
{regs_nav(reg)}</div></section>
<div class="wrap body">
<div class="ag-f"><label for="f-q">Cerca<input type="search" id="f-q" placeholder="es. digitalizzazione, energia, startup"></label>
<label for="f-imp">Destinatari<select id="f-imp"><option value="">Tutti</option><option value="1" selected>Per imprese</option></select></label>
<label for="f-reg">Regione<select id="f-reg"><option value="">Tutta Italia</option>{reg_opts}</select></label>
<label for="f-forma">Forma<select id="f-forma"><option value="">Tutte</option>{"".join(f'<option value="{escape(f)}">{escape(FORMA_SHORT.get(f, f))}</option>' for f in forme)}</select></label>
<label for="f-ob">Finalità<select id="f-ob"><option value="">Tutte</option>{"".join(f"<option>{escape(x)}</option>" for x in obiettivi)}</select></label>
<label for="f-dim">Dimensione<select id="f-dim"><option value="">Tutte</option><option>Microimpresa</option><option>Piccola Impresa</option><option>Media Impresa</option><option>Grande Impresa</option></select></label>
<label for="f-plazo">Scadenza<select id="f-plazo"><option value="">Aperte</option><option value="15">Chiudono entro 15 giorni</option><option value="60">Chiudono entro 60 giorni</option><option value="sp">A sportello</option><option value="soon">In arrivo</option></select></label>
<label for="f-sort">Ordina<select id="f-sort"><option value="fim">Scadenza più vicina</option><option value="dot">Stanziamento maggiore</option></select></label></div>
<div class="ag-bar"><h2 id="rt">Agevolazioni aperte <span id="n">({len(o)})</span></h2><button class="ag-b" id="reset" type="button">Azzera i filtri</button></div>
<div class="ag-list" id="list">{"".join(card_html(v, today) for v in o[:24])}</div><div class="ag-more"><button class="ag-b" id="more" type="button">Mostra altre</button></div>
{full}<p class="ag-src">Bandi europei: <a href="https://calls.ullswaterinvestments.com/">bandi UE aperti</a>. Gare d'appalto: <a href="https://tenders.ullswaterinvestments.com/it/italia/">gare d'appalto in Italia</a>. <a href="/it/agevolazioni/agevolazioni.json">Dati in JSON</a>.</p>
{src_note}</div>{help_band}
<script>{{const DATA={data};const TODAY="{today}";const REG="{escape(reg)}";
{JS}}}</script>"""
        its = [("Home", "/it/"), ("Agevolazioni in Italia", "/it/agevolazioni/")] + ([(reg, path)] if reg else [])
        doc(path, title, desc, body, [bc(its), {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "numberOfItems": len(o),
                                                "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": base + v["url"], "name": v["titolo"]} for i, v in enumerate(o[:100])]}], ctx)

    search_page("/it/agevolazioni/", "", "Agevolazioni e incentivi per le imprese in Italia",
                "Tutti gli incentivi aperti del catalogo nazionale «Incentivi Italia»: Stato, Regioni, Province autonome, Camere di commercio e altri enti, "
                "con scadenza, stanziamento, forma dell'agevolazione e la scheda ufficiale. Dati aggiornati al " + fdate(updated) + ".",
                '<a href="/it/">Home</a> › Agevolazioni in Italia',
                f"Agevolazioni e incentivi per le imprese in Italia ({s['open']} aperti) | Ullswater Investments",
                f"Cerca tra i {s['open']} incentivi aperti in Italia (Stato, Regioni, Camere di commercio): fondo perduto, prestiti agevolati, garanzie. Scadenze, importi e schede ufficiali.")
    for r in REGIONS:
        search_page(f"/it/agevolazioni/{slug(r)}/", r, f"Agevolazioni per le imprese in {r}",
                    f"Gli incentivi aperti per le imprese che operano in {r}: misure regionali e nazionali del catalogo «Incentivi Italia», con scadenza, importi e scheda ufficiale.",
                    f'<a href="/it/">Home</a> › <a href="/it/agevolazioni/">Agevolazioni in Italia</a> › {escape(r)}',
                    f"Agevolazioni per le imprese in {r} ({counts[r]} aperte) | Ullswater Investments",
                    f"Incentivi aperti per le imprese in {r}: bandi regionali e nazionali a fondo perduto, prestiti agevolati e garanzie, con scadenze e schede ufficiali.")

    # ---- one page per incentive
    for v in allv:
        x = items[v["id"]]
        closed, soon = v["stato"] == "chiuso", v["stato"] == "in arrivo"
        if v["chiusura"]:
            d = days_left(v["chiusura"], today)
            pz = f"Chiuso il {fdate(v['chiusura'])}" if closed else f"Fino al {fdate(v['chiusura'])}" + ("" if soon else f" ({'oggi' if d == 0 else 'domani' if d == 1 else f'mancano {d} giorni'})")
        else:
            pz = "A sportello, senza scadenza indicata"
        rng = lambda a, b: " – ".join(eur(n) for n in (a, b) if n) or "Non indicato"  # noqa: E731
        rows = [("Ente concedente", escape(v["ente"] or "—")), ("Territorio", escape(", ".join(v["regioni"]) if v["regione"] not in (ALL,) else ALL)),
                ("Apertura", escape(fdate(v["apertura"]) if v["apertura"] else "—")), ("Scadenza", escape(pz)),
                ("Forma dell'agevolazione", escape(", ".join(v["forme"]) or "—")), ("Stanziamento", eur(v["stanziamento"])),
                ("Spesa ammessa", rng(x.get("spesa_min"), x.get("spesa_max"))), ("Agevolazione concedibile", rng(x.get("agev_min"), x.get("agev_max"))),
                ("Dimensione dei beneficiari", escape(", ".join(v["dimensioni"]) or "—")), ("Soggetti", escape(", ".join(x["soggetti"][:10]) or "—"))]
        if v["obiettivi"]:
            rows.append(("Finalità", escape(", ".join(v["obiettivi"]))))
        if x.get("costi"):
            rows.append(("Costi ammessi", escape(", ".join(x["costi"][:12]))))
        if x.get("settori"):
            rows.append(("Settori", escape(", ".join(x["settori"][:14]) + (" e altri" if len(x["settori"]) > 14 else ""))))
        if x.get("ambito"):
            rows.append(("Ambito territoriale", escape(", ".join(x["ambito"]))))
        if x.get("norma"):
            rows.append(("Base normativa", escape(x["norma"][:300])))
        if x.get("note_date"):
            rows.append(("Note su apertura e chiusura", escape(x["note_date"][:400])))
        desc_html = "".join((f"<h2>{escape(h)}</h2>" if h else "") + "".join(f"<p>{escape(p)}</p>" for p in re.split(r"\n{2,}", t) if p.strip())
                            for h, t in sections(x.get("descrizione") or ""))
        q = [f"Chi può presentare domanda per «{v['titolo'][:80]}»?", "Quali spese sono ammissibili?", "Mi aiutate a preparare la domanda?"]
        ask = '<h2>Chieda all\'assistente</h2><div class="ag-ask">' + "".join(f'<button type="button" data-uaa-q="{escape(t)}">{escape(t)}</button>' for t in q) + "</div>"
        links = ""
        if x.get("link"):
            links += f'<a class="ag-b p" href="{escape(x["link"])}" target="_blank" rel="noopener nofollow">Pagina ufficiale della misura ↗</a>'
        if x.get("link_domande"):
            links += f'<a class="ag-b" href="{escape(x["link_domande"])}" target="_blank" rel="noopener nofollow">Piattaforma per la domanda ↗</a>'
        links += f'<a class="ag-b" href="{CATALOGO}" target="_blank" rel="noopener">Catalogo Incentivi Italia ↗</a>'
        reg_link = f'/it/agevolazioni/{slug(v["regione"])}/' if v["regione"] in REGIONS else "/it/agevolazioni/"
        ob = set(v["obiettivi"])
        sim = hubs.similar(v["url"], [li(w) for w in idx if w["regione"] == v["regione"]]
                           + [li(w) for w in idx if w["regione"] != v["regione"] and ob & set(w["obiettivi"])], "it")  # S-07
        body = (f'<section class="ag-hero"><div class="wrap"><div class="crumbs"><a href="/it/">Home</a> › <a href="/it/agevolazioni/">Agevolazioni in Italia</a> › '
                + (f'<a href="{reg_link}">{escape(v["regione"])}</a> › ' if v["regione"] in REGIONS else "") + f'Scheda</div>'
                f'<h1 style="font-size:34px">{escape(v["titolo"])}</h1><p class="lead">{escape(v["ente"] or "—")} · {escape(v["regione"])}</p></div></section>'
                f'<div class="wrap body"><div class="ag-doc"><div>'
                + ('<p class="ag-closed">Questa agevolazione è chiusa. Veda le <a href="/it/agevolazioni/">agevolazioni aperte</a> o ci chieda di avvisarla della prossima.</p>' if closed else "")
                + (f'<p class="ag-soon">Questa agevolazione apre il {fdate(v["apertura"])}. Può già preparare la domanda.</p>' if soon else "")
                + f'<div class="ag-tags" style="margin-bottom:12px">{tags_html(v)}</div><table class="ag-kv"><tbody>{"".join(f"<tr><th scope=row>{k}</th><td>{val}</td></tr>" for k, val in rows)}</tbody></table>'
                + desc_html + ask + f'<div class="ag-links" style="margin-top:18px">{links}</div>' + sim + f'{src_note}</div>'
                f'<aside class="ag-side"><div class="ag-m">{"Stato" if closed else "Scadenza"}</div><div class="big">{escape(fdate(v["chiusura"]) if v["chiusura"] else "Aperto")}</div>'
                f'<div class="ag-m">{escape(pz)}</div><div class="ag-m">Agevolazione massima</div><div class="big" style="font-size:22px">{eur(v["agev_max"])}</div>'
                f'<a class="ag-b p" href="{book}" target="_blank" rel="noopener">Vi aiutiamo a preparare la domanda</a><a class="ag-b" href="mailto:{email}?subject={urllib.parse.quote("Agevolazione " + v["id"])}">{email}</a>'
                f'<a class="ag-b" href="{reg_link}">Altre agevolazioni{" in " + escape(v["regione"]) if v["regione"] in REGIONS else " in Italia"}</a></aside></div></div>{tail_js}')
        ctx = '<script type="application/json" id="uaa-ctx">' + json.dumps({"sugerite": q, "suggested": q}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        first = re.sub(r"^Cos'è\s+", "", (x.get("descrizione") or "")).strip()
        desc = f"{v['titolo']}: {first[:180]}… {pz}. {', '.join(FORMA_SHORT.get(f, f) for f in v['forme'][:2])}."[:300]
        its = [("Home", "/it/"), ("Agevolazioni in Italia", "/it/agevolazioni/")] + ([(v["regione"], reg_link)] if v["regione"] in REGIONS else []) + [(v["titolo"][:60], v["url"])]
        doc(v["url"], f"{v['titolo'][:80]} | Agevolazioni in Italia · Ullswater", desc, body, [bc(its), grant_ld(v, x, base)], ctx, noindex=not indexable(v))  # S-05, S-06

    out = site_dir / "it" / "agevolazioni" / "agevolazioni.json"
    out.write_text(json.dumps(
        {"updated": updated, "source": "Incentivi Italia, catalogo nazionale degli incentivi (MIMIT, open data)", "count": len(live),
         "incentives": [{**v, "url": base + v["url"], "link": items[v["id"]].get("link"), "descrizione": (items[v["id"]].get("descrizione") or "")[:1500]} for v in live]},
        ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"agevolazioni_it: {len(paths)} pages ({s['open']} open, {s['soon']} scheduled)")
    return paths


JS = r"""const $=id=>document.getElementById(id);const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const st={q:"",imp:"1",reg:REG,forma:"",ob:"",dim:"",plazo:"",sort:"fim",shown:24};const M=["gen","feb","mar","apr","mag","giu","lug","ago","set","ott","nov","dic"];
const FS={"Contributo/Fondo perduto":"Fondo perduto","Prestito/Anticipo rimborsabile":"Prestito agevolato","Interventi a garanzia":"Garanzia","Riduzione dei contributi di previdenza sociale":"Sgravio contributivo"};
const days=f=>Math.round((Date.parse(f)-Date.parse(TODAY))/864e5);const fdate=f=>{if(!f)return"Senza data";const[y,m,d]=f.split("-");return +d+" "+M[+m-1]+" "+y};
const eur=n=>!n?"Non indicato":n>=1e6?(n/1e6).toLocaleString("it-IT",{maximumFractionDigits:1})+" M€":n>=1e3?Math.round(n/1e3).toLocaleString("it-IT")+" mila €":Math.round(n).toLocaleString("it-IT")+" €";
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"");
function ok(x){if(st.plazo==="soon"){if(x.stato!=="in arrivo")return false}else{if(x.stato!=="aperto")return false;if(st.plazo==="sp"&&x.chiusura)return false;if(st.plazo&&st.plazo!=="sp"&&(!x.chiusura||days(x.chiusura)>+st.plazo))return false}
if(st.imp&&!x.imprese)return false;if(st.reg&&!x.regioni.includes(st.reg)&&x.regione!=="Tutta Italia")return false;if(st.forma&&!x.forme.includes(st.forma))return false;
if(st.ob&&!x.obiettivi.includes(st.ob))return false;if(st.dim&&!x.dimensioni.includes(st.dim))return false;
if(st.q){const h=norm(x.titolo+" "+x.ente+" "+x.obiettivi.join(" "));if(!norm(st.q).split(/\s+/).every(w=>h.includes(w)))return false}return true}
function sc(x){if(x.stato==="in arrivo")return`<b>Apre il ${fdate(x.apertura)}</b>In arrivo`;if(!x.chiusura)return"<b>Aperto</b>A sportello / senza scadenza";const d=days(x.chiusura);
return`<b class="${d<=15?"ag-urg":""}">${d===0?"Chiude oggi":d===1?"Chiude domani":"Mancano "+d+" giorni"}</b>${fdate(x.chiusura)}`}
function card(x){return`<article class="ag-c"><h3><a href="${x.url}">${esc(x.titolo)}</a></h3><div class="ag-m">${esc(x.ente||"—")} · ${esc(x.regione)}</div>
<div class="ag-tags">${x.forme.slice(0,3).map(f=>`<span class="ag-tag${f==="Contributo/Fondo perduto"?" fp":""}">${esc(FS[f]||f)}</span>`).join("")}${x.imprese?'<span class="ag-tag co">Per imprese</span>':""}</div>
<div class="ag-fx"><div>${sc(x)}</div><div><b>${eur(x.stanziamento)}</b>Stanziamento</div><div><b>${eur(x.agev_max)}</b>Agevolazione max</div></div>
<div class="ag-links"><a class="ag-b" href="${x.url}">Vedi la scheda</a></div></article>`}
function render(){const r=DATA.filter(ok);r.sort((a,b)=>st.sort==="dot"?(b.stanziamento||0)-(a.stanziamento||0):(a.chiusura||"9999").localeCompare(b.chiusura||"9999"));
$("n").textContent="("+r.length+")";$("rt").firstChild.textContent=st.plazo==="soon"?"Agevolazioni in arrivo ":"Agevolazioni aperte ";
$("list").innerHTML=r.length?r.slice(0,st.shown).map(card).join(""):`<div class="ag-empty">Nessuna agevolazione con questi filtri. Provi a toglierne qualcuno.</div>`;
$("more").style.display=r.length>st.shown?"":"none";$("more").textContent=`Mostra altre (${Math.max(0,r.length-st.shown)} rimanenti)`}
const bind=(id,k,ev="change")=>$(id).addEventListener(ev,e=>{st[k]=e.target.value;st.shown=24;render()});
bind("f-q","q","input");bind("f-imp","imp");bind("f-reg","reg");bind("f-forma","forma");bind("f-ob","ob");bind("f-dim","dim");bind("f-plazo","plazo");bind("f-sort","sort");
$("more").addEventListener("click",()=>{st.shown+=24;render()});
$("reset").addEventListener("click",()=>{Object.assign(st,{q:"",imp:"",reg:"",forma:"",ob:"",dim:"",plazo:"",sort:"fim",shown:24});["f-q","f-imp","f-reg","f-forma","f-ob","f-dim","f-plazo"].forEach(i=>$(i).value="");$("f-sort").value="fim";render()});
render();"""


if __name__ == "__main__":  # refresh the committed snapshot from a file downloaded on a computer that can reach incentivi.gov.it
    if len(sys.argv) < 2:
        sys.exit("usage: python scripts/agevolazioni_it.py OpenData_Incentivi.json")
    recs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    from_records(recs)
