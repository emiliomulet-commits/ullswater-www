"""Apoios em Portugal: Portuguese-only section /pt/apoios/ built from the notices (avisos) of Portugal 2030.

Every build:
1. Reads the open (estado 7) and scheduled (estado 6) notices of every Portugal 2030 programme through the public API
   of portugal2030.pt (wp-json/avisos/query, 5 notices per page).
2. Keeps open and scheduled notices, and closed ones for 90 days after their deadline so their pages do not vanish.
3. Writes /pt/apoios/ (search page), one page per notice (/pt/apoios/aviso/<codigo>/, schema.org MonetaryGrant)
   and /pt/apoios/apoios.json (read by the AI assistant).

State is kept in content/apoios_pt_cache.json (committed by the workflow) so the site still builds when the API is down.
The names of the officials who uploaded each document are dropped (personal data, not needed).
Source: Portugal 2030 (Agência para o Desenvolvimento e Coesão), https://portugal2030.pt/avisos/
"""
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "content" / "apoios_pt_cache.json"
API = "https://portugal2030.pt/wp-json/avisos/query"
DOWNLOAD = "https://portugal2030.pt/wp-json/avisos/download?"
AVISOS = "https://portugal2030.pt/avisos/"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; UllswaterInvestments-ApoiosPortugal/1.0; +https://www.ullswaterinvestments.com/pt/apoios/)",
           "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest"}
PROGRAM_IDS = list(range(100, 124))
KEEP_CLOSED_DAYS = 90
ALL = "Todo o país"
REGION = {"NORTE2030": "Norte", "CENTRO2030": "Centro", "LISBOA2030": "Lisboa", "ALENTEJO2030": "Alentejo", "ALGARVE2030": "Algarve",
          "ACORES2030": "Açores", "MADEIRA2030": "Madeira"}
REGIONS = ["Norte", "Centro", "Lisboa", "Alentejo", "Algarve", "Açores", "Madeira"]
PROG_SHORT = {"COMPETE2030": "COMPETE 2030 (Inovação e Transição Digital)", "SUSTENTAVEL2030": "Sustentável 2030 (Ação Climática)",
              "PESSOAS2030": "Pessoas 2030 (Demografia, Qualificações e Inclusão)", "MAR2030": "Mar 2030 (pescas e aquicultura)",
              "FAMI2030": "FAMI 2030 (Asilo, Migração e Integração)", "PAT2030": "Assistência Técnica 2030"}
FUND_SHORT = {"Fundo Europeu de Desenvolvimento Regional": "FEDER", "Fundo Social Europeu Mais": "FSE+", "Fundo de Coesão": "Fundo de Coesão",
              "Fundo Europeu dos Assuntos Marítimos, das Pescas e da Aquicultura": "FEAMPA", "Fundo para uma Transição Justa": "FTJ",
              "Fundo para o Asilo, a Migração e a Integração": "FAMI"}
# Who a notice is for, from its title and operation types (indicative: the official notice is the reference)
COMPANY = re.compile(r"\bSI\b|SIAC|SICE|SIID|SITCE|SIIDE|\bSTEP\b|Sistema de Incentivos|\bPME\b|empresas\b|empresarial|Inova[cç][aã]o Produtiva|I&D|"
                     r"pescador|a bordo|aquicultura|Contrata[cç][aã]o|Construir 2030|Empreendedorismo|Est[aá]gios|INOV|Transforma[cç][aã]o de Produtos|operadores", re.I)
PUBLIC_TITLE = re.compile(r"Administra[cç][aã]o P[uú]blica|administra[cç][aã]o local|[AÁ]reas de Acolhimento|acolhimento empresarial|Infraestruturas|Incubadoras|"
                          r"entidade gestora|recolha de dados|cidad[aã]os e empresas|capacita[cç][aã]o institucional|Patrim[oó]nio|associativismo|A[cç][oõ]es Coletivas", re.I)
LOCAL = re.compile(r"\bEDL\b|\bGAL\b|Desenvolvimento Local", re.I)
MESES = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."]


def slug(s):
    s = unicodedata.normalize("NFD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def page(estado, p, tries=5):
    data = [("estadoAvisoId", estado), ("page", p)] + [("programaId[]", i) for i in PROGRAM_IDS]
    for k in range(tries):
        try:
            req = urllib.request.Request(API, data=urllib.parse.urlencode(data).encode(), headers=HEADERS)
            return json.loads(urllib.request.urlopen(req, timeout=90).read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            time.sleep(2 + 3 * k)
    raise RuntimeError(f"portugal2030 API failed (estado {estado}, page {p})")


def fetch(estado, max_pages=200):
    out, seen = [], set()
    for p in range(max_pages):
        av = page(estado, p).get("avisos") or []
        new = [a for a in av if a["aviso"]["avisoGlobalId"] not in seen]
        for a in new:
            seen.add(a["aviso"]["avisoGlobalId"])
        out += new
        if len(av) < 5 or not new:
            break
        time.sleep(0.3)
    return out


def reduce(a, estado):
    """Keep what the pages need; drop the uploaders' names."""
    av, cal = a["aviso"], a.get("calendario") or {}
    est = a.get("estrutura") or []
    uniq = lambda xs: list(dict.fromkeys(x for x in xs if x))  # noqa: E731
    marcas = uniq(e.get("marca") for e in est)
    return {
        "codigo": av.get("codigoAviso"), "gid": av.get("avisoGlobalId"), "titulo": (av.get("designacaoPT") or "").strip(), "titulo_en": (av.get("designacaoEN") or "").strip(),
        "marcas": marcas, "programas": uniq(e.get("programaOperacionalDesignacao") for e in est),
        "fundos": uniq(FUND_SHORT.get(e.get("fundoDesignacao"), e.get("fundoDesignacao")) for e in est),
        "objetivos": uniq(e.get("objetivoEspecificoDesignacao") for e in est), "prioridades": uniq(e.get("prioridadeDesignacao") for e in est),
        "tipologias": uniq((e.get("tipologiaOperacaoDesignacao") or e.get("tipologiaIntervencaoDesignacao") or e.get("tipologiaAcaoDesignacao") or "").strip() for e in est),
        "acoes": uniq((e.get("tipologiaAcaoDesignacao") or "").strip() for e in est),
        "territorial": av.get("instrumentoTerritorialDesignacao"),
        "dotacao": sum(e.get("dotacao") or 0 for e in est) or None,
        "publicado": (cal.get("dataPublicacao") or "")[:10] or None, "inicio": (cal.get("dataInicio") or "")[:10] or None,
        "fim": (cal.get("dataFimAtual") or cal.get("dataFim") or "")[:10] or None, "decisao_dias": cal.get("tempoMedioDecisaoFinal"),
        "estado_api": estado, "alterado": (av.get("dataUltimaAlteracao") or "")[:10] or None,
        "documentos": [{"nome": d.get("documentoDesignacao"), "tipo": d.get("tipoDocumentoDesignacao"),
                        "url": DOWNLOAD + urllib.parse.urlencode({"container": d.get("container"), "path": d.get("path"), "filename": d.get("documentoDesignacao")})}
                       for d in a.get("documentos") or [] if d.get("path")],
    }


def load_cache():
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"updated": None, "items": {}}


def refresh(today=None):
    today = (today or date.today()).isoformat()
    cache = load_cache()
    items = cache.get("items") or {}
    got = {}
    for estado in (7, 6):
        for a in fetch(estado):
            x = reduce(a, estado)
            if x["codigo"]:
                got[x["codigo"]] = x
    if not got:
        raise RuntimeError("portugal2030 API returned no notices")
    lim = (date.fromisoformat(today) - timedelta(days=KEEP_CLOSED_DAYS)).isoformat()
    for k, x in list(items.items()):  # notices no longer listed as open/scheduled: closed; keep them for 90 days
        if k not in got:
            x["estado_api"] = 8
            if (x.get("fim") or "0000") < lim:
                del items[k]
    items.update(got)
    cache = {"updated": today, "source": AVISOS, "items": items}
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print(f"apoios_pt: {len(got)} open or scheduled notices, {len(items)} in cache")
    return cache


def programa(x):
    m = x["marcas"]
    if len(m) == 1:
        return PROG_SHORT.get(m[0]) or ("Regional " + REGION[m[0]] if m[0] in REGION else m[0])
    return "Vários programas"


def para(x):
    t = x["titulo"]
    if PUBLIC_TITLE.search(t) and not re.search(r"Empresas|a Bordo|Inova[cç][aã]o Produtiva", t, re.I):
        return "Entidades públicas e outras"
    if LOCAL.search(t):
        return "Empresas e entidades públicas"
    if COMPANY.search(" ".join([t] + x["tipologias"] + x["acoes"])):
        return "Empresas"
    return "Entidades públicas e outras"


def region(x):
    regs = [REGION[m] for m in x["marcas"] if m in REGION]
    if regs:
        return regs[0] if len(set(regs)) == 1 and len(regs) == len(x["marcas"]) else ALL
    m = re.search(r"A[cç]ores|Madeira|Algarve|Alentejo", x["titulo"], re.I)  # national programmes (Mar 2030) with a regional local action group
    return {"acores": "Açores", "açores": "Açores", "madeira": "Madeira", "algarve": "Algarve", "alentejo": "Alentejo"}.get(m.group(0).lower(), ALL) if m else ALL


def status(x, today):
    if x.get("estado_api") == 8 or (x.get("fim") and x["fim"] < today):
        return "fechado"
    if x.get("inicio") and x["inicio"] > today:
        return "brevemente"
    return "aberto"


def view(x, today):
    return {"codigo": x["codigo"], "titulo": x["titulo"], "titulo_en": x.get("titulo_en"), "regiao": region(x), "programa": programa(x),
            "programas": x["programas"], "fundos": x["fundos"], "para": para(x), "dotacao": x["dotacao"], "inicio": x["inicio"], "fim": x["fim"],
            "estado": status(x, today), "tipologias": x["tipologias"][:12], "url": f"/pt/apoios/aviso/{slug(x['codigo'])}/"}


def eur(n):
    if not n:
        return "Não indicado"
    if n >= 1e6:
        return f"{n / 1e6:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".").replace(",0", "") + " M€"
    if n >= 1e3:
        return f"{round(n / 1e3):,}".replace(",", ".") + " mil €"
    return f"{round(n):,} €".replace(",", ".")


def fdate(iso):
    if not iso:
        return "Sem data"
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {y}"


def days_left(iso, today):
    return (date.fromisoformat(iso[:10]) - date.fromisoformat(today)).days


def summary(cache=None, today=None):
    today = (today or date.today()).isoformat()
    cache = cache or load_cache()
    vs = [view(x, today) for x in cache["items"].values()]
    op = [v for v in vs if v["estado"] == "aberto"]
    lim = (date.fromisoformat(today) + timedelta(days=7)).isoformat()
    return {"updated": cache.get("updated") or today, "open": len(op), "soon": sum(1 for v in vs if v["estado"] == "brevemente"),
            "companies": sum(1 for v in op if v["para"] != "Entidades públicas e outras"),
            "budget": sum(v["dotacao"] or 0 for v in op), "closing7": sum(1 for v in op if v["fim"] and today <= v["fim"] <= lim)}


CSS = """.ap-hero{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);color:#fff}.ap-hero .wrap{padding:44px 22px 40px}
.ap-hero h1{font-size:42px;line-height:1.08;margin:0 0 12px;color:#fff}.ap-hero .lead{font-size:18px;margin:0 0 18px;max-width:70ch}
.ap-stats{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 0;padding:0;list-style:none}.ap-stats li{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:12px;padding:10px 14px;color:#d5dcef;font-size:14px}
.ap-stats b{display:block;font-size:26px;color:var(--gold);line-height:1.1}
.ap .wrap.body{padding-top:30px;padding-bottom:20px}
.ap select,.ap input[type=search]{font:inherit;font-size:16px;min-height:44px;border-radius:9px;border:1px solid var(--line);padding:8px 12px;background:#fff;color:var(--ink);width:100%}
.ap select:focus-visible,.ap input:focus-visible,.ap button:focus-visible,.ap a:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.ap-f{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;align-items:end}.ap-f label{display:grid;gap:4px;font-size:14px;color:var(--muted)}
.ap-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:24px 0 12px}.ap-bar h2{margin:0;font-size:24px}
.ap-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:14px}
.ap-c{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:9px}.ap-c:hover{border-color:var(--gold)}
.ap-c h3{margin:0;font-size:17px;line-height:1.3}.ap-c h3 a{color:var(--navy);text-decoration:none}.ap-c h3 a:hover{text-decoration:underline}
.ap-m{font-size:14px;color:var(--muted)}.ap-tags{display:flex;flex-wrap:wrap;gap:6px}
.ap-tag{font-size:12.5px;border-radius:999px;padding:2px 10px;background:#f1f3f7;color:var(--ink)}.ap-tag.eu{background:#eef1fa;color:var(--navy);font-weight:700}.ap-tag.co{background:#fbf6e6;color:#7a5b00;font-weight:700}
.ap-fx{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;border-top:1px solid var(--line);padding-top:9px}
.ap-fx div{font-size:13px;color:var(--muted)}.ap-fx b{display:block;font-size:15px;color:var(--ink)}.ap-urg{color:#b42318!important}
.ap-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}.ap-b{display:inline-flex;align-items:center;min-height:40px;padding:6px 12px;border-radius:8px;border:1px solid var(--line);text-decoration:none;font-size:14px;font-weight:600;color:var(--navy);background:#fff;font-family:inherit;cursor:pointer}
.ap-b.p{background:var(--navy);color:#fff;border-color:var(--navy)}.ap-b.p:hover{background:var(--navy2);color:#fff}
.ap-empty{padding:28px;border:1px dashed var(--line);border-radius:12px;text-align:center;color:var(--muted)}.ap-more{display:flex;justify-content:center;margin-top:18px}
.ap-src{font-size:13.5px;color:var(--muted);margin-top:26px;max-width:90ch}
.ap-doc{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:32px;align-items:start}.ap-doc h2{font-size:24px;margin:26px 0 10px}
.ap-kv{width:100%;border-collapse:collapse;font-size:15px;table-layout:fixed;overflow-wrap:anywhere}.ap-kv th{text-align:left;font-weight:600;color:var(--muted);padding:9px 12px 9px 0;vertical-align:top;width:36%;border-bottom:1px solid var(--line)}.ap-kv td{padding:9px 0;border-bottom:1px solid var(--line)}
.ap-side{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:18px;display:grid;gap:10px;position:sticky;top:86px}
.ap-side .big{font-size:28px;font-weight:800;color:var(--navy);line-height:1.1}.ap-closed{background:#fdecea;color:#8a1c13;border-radius:8px;padding:10px 12px;font-weight:600}
.ap-soon{background:#eef1fa;color:var(--navy);border-radius:8px;padding:10px 12px;font-weight:600}
.ap-docs{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:minmax(0,1fr);gap:6px}.ap-docs li{min-width:0}.ap-docs a{overflow-wrap:anywhere;display:flex;gap:8px;align-items:baseline;text-decoration:none;color:var(--navy);font-weight:600}.ap-docs small{color:var(--muted);font-weight:400}
.ap-ask{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.ap-ask button{font:inherit;font-size:14.5px;text-align:left;background:#f4f6fb;color:var(--navy);border:1px solid #d7dbe6;border-radius:999px;padding:8px 14px;min-height:40px;cursor:pointer}
.ap-ask button:hover{border-color:var(--navy)}
@media(max-width:900px){.ap-doc{grid-template-columns:minmax(0,1fr)}.ap-side{position:static}.ap-hero h1{font-size:32px}}
@media(max-width:600px){.ap-fx{grid-template-columns:repeat(2,minmax(0,1fr))}.ap-kv th{width:44%}}"""


def plazo(v, today):
    if v["estado"] == "brevemente":
        return f'<b>Abre a {fdate(v["inicio"])}</b>Brevemente'
    if not v["fim"]:
        return "<b>Aberto</b>Sem data de fecho"
    d = days_left(v["fim"], today)
    if d < 0:
        return f"<b>Fechado</b>{fdate(v['fim'])}"
    return f'<b class="{"ap-urg" if d <= 15 else ""}">{"Fecha hoje" if d == 0 else "Fecha amanhã" if d == 1 else f"Faltam {d} dias"}</b>{fdate(v["fim"])}'


def card_html(v, today):
    tags = "".join(f'<span class="ap-tag eu">{escape(f)}</span>' for f in v["fundos"])
    tags += f'<span class="ap-tag{" co" if v["para"] != "Entidades públicas e outras" else ""}">{escape(v["para"])}</span>'
    return (f'<article class="ap-c"><h3><a href="{v["url"]}">{escape(v["titulo"])}</a></h3>'
            f'<div class="ap-m">{escape(v["programa"])} · {escape(v["regiao"])} · {escape(v["codigo"])}</div><div class="ap-tags">{tags}</div>'
            f'<div class="ap-fx"><div>{plazo(v, today)}</div><div><b>{eur(v["dotacao"])}</b>Dotação</div><div><b>{escape(v["tipologias"][0][:40] if v["tipologias"] else "—")}</b>Tipologia</div></div>'
            f'<div class="ap-links"><a class="ap-b" href="{v["url"]}">Ver ficha</a></div></article>')


def grant_ld(v, base):
    ld = {"@context": "https://schema.org", "@type": "MonetaryGrant", "@id": base + v["url"] + "#grant", "name": v["titulo"], "identifier": v["codigo"],
          "url": base + v["url"], "sameAs": AVISOS, "funder": [{"@type": "GovernmentOrganization", "name": p} for p in v["programas"]],
          "areaServed": {"@type": "Place", "name": "Portugal" if v["regiao"] == ALL else v["regiao"] + ", Portugal"}, "inLanguage": "pt-PT",
          "description": f"Aviso {v['codigo']} do Portugal 2030 ({', '.join(v['programas'])}). Fundos: {', '.join(v['fundos']) or 'n.d.'}."}
    if v["dotacao"]:
        ld["amount"] = {"@type": "MonetaryAmount", "currency": "EUR", "value": v["dotacao"]}
    if v["inicio"]:
        ld["startDate"] = v["inicio"]
    if v["fim"]:
        ld["endDate"] = v["fim"]
    return ld


def build(site_dir, base, chrome, today=None, cache=None, staging=False, book="", email=""):
    """Write every /pt/apoios/ page. chrome = {"head", "header", "footer", "tail"} taken from a /pt/ page. Returns the list of paths."""
    today = (today or date.today()).isoformat()
    cache = cache or load_cache()
    allv = [view(x, today) for x in cache["items"].values()]
    live = [v for v in allv if v["estado"] != "fechado"]
    live.sort(key=lambda v: (v["estado"] == "brevemente", v["fim"] or "9999", v["titulo"]))
    updated = cache.get("updated") or today
    paths = []
    robots = '<meta name="robots" content="noindex,nofollow">' if staging else '<meta name="robots" content="index,follow,max-image-preview:large">'
    org_ld = {"@type": "ProfessionalService", "@id": base + "/#org", "name": "Ullswater Investments", "url": base + "/"}

    def bc(items):
        return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": base + u} for i, (n, u) in enumerate(items)]}

    def doc(path, title, desc, body, lds, extra="", noindex=False):
        hdr = chrome["header"].replace(' aria-current="page"', "")
        sw = ('<nav class="lang" aria-label="Idioma"><a href="/" hreflang="en" lang="en" data-lang="en">EN</a><a href="/es/" hreflang="es" lang="es" data-lang="es">ES</a>'
              f'<a href="/it/" hreflang="it" lang="it" data-lang="it">IT</a><a href="{path}" hreflang="pt" lang="pt" data-lang="pt" aria-current="true">PT</a></nav>')
        hdr = re.sub(r'<nav[^>]*class="lang"[^>]*>.*?</nav>', sw, hdr, count=1, flags=re.S)
        ld = {"@context": "https://schema.org", "@graph": [org_ld] + lds}
        html = f"""<!doctype html><html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><link rel="canonical" href="{base}{path}"><link rel="alternate" hreflang="pt" href="{base}{path}">{robots if staging or not noindex else '<meta name="robots" content="noindex,follow">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Ullswater Investments · EU Funding Advisors"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{base}{path}"><meta property="og:locale" content="pt_PT"><meta property="og:image" content="{base}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
{chrome["head"]}<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>{extra}</head><body>
{hdr}<main id="main" class="ap">{body}</main>{chrome["footer"]}{chrome["tail"]}</body></html>"""
        d = site_dir / path.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html, encoding="utf-8")
        paths.append(path)

    src_note = (f'<p class="ap-src">Fonte: avisos de abertura de candidaturas do <a href="{AVISOS}" target="_blank" rel="noopener">Portugal 2030</a> '
                f'(programas temáticos, regionais e Mar 2030). Atualizado a {fdate(updated)}. A indicação «para empresas» é automática, a partir das tipologias de operação: '
                f'confirme sempre os beneficiários no aviso oficial antes de se candidatar.</p>')
    help_band = (f'<section class="band alt"><div class="wrap"><div class="cta"><div><h2>Quer saber que apoio se adequa ao seu projeto?</h2>'
                 f'<p>Analisamos o seu caso, combinamos apoios portugueses, Interreg Espanha-Portugal e programas europeus e preparamos a candidatura.</p></div><div class="actions" style="margin:0">'
                 f'<a class="btn" href="{book}" target="_blank" rel="noopener">Marque uma reunião</a><a class="btn ghost" style="white-space:normal;overflow-wrap:anywhere" href="mailto:{email}?subject=Apoios%20em%20Portugal">{email}</a></div></div></div></section>')
    tail_js = ("<script>(function(){function go(q){q=(q||'').trim();if(!q)return;if(window.UAA&&window.UAA.ask)window.UAA.ask(q);else(window.UAA_Q=window.UAA_Q||[]).push(q)}"
               "document.querySelectorAll('[data-uaa-q]').forEach(function(b){b.addEventListener('click',function(){go(b.getAttribute('data-uaa-q'))})})})()</script>")

    # S-05: a notice is indexable only if it is open or scheduled and has enough text of its own (Portugal 2030 publishes
    # no description, only typologies, objectives and priorities, so the 120 words of the other countries would leave 236 of
    # 239 notices out of Google, although Portugal brings clicks today: here only the nearly empty ones are left out)
    import hubs

    def own_words(v):
        x = cache["items"][v["codigo"]]
        return len(" ".join(sum((x.get(k) or [] for k in ("tipologias", "objetivos", "prioridades", "acoes")), [])).split())

    def indexable(v):
        return v["estado"] != "fechado" and own_words(v) >= hubs.MIN_WORDS_PT
    idx = sorted((v for v in allv if indexable(v)), key=lambda v: (v["fim"] or "9999", v["titulo"]))

    def li(v):
        return (v["url"], f'{v["titulo"]} ({v["codigo"]})', f'{v["programa"]} · ' + (f'até {fdate(v["fim"])}' if v["fim"] else "sem data de fecho"))
    print(f"apoios_pt: {len(idx)} of {len(live)} open or scheduled notices indexable")

    # ---- search page
    op = [v for v in live if v["estado"] == "aberto"]
    s = summary(cache, date.fromisoformat(today))
    keys = ("codigo", "titulo", "regiao", "programa", "fundos", "para", "dotacao", "inicio", "fim", "estado", "tipologias", "url")
    data = json.dumps([{k: v[k] for k in keys} for v in live], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    progs = sorted({v["programa"] for v in live})
    funds = sorted({f for v in live for f in v["fundos"]})
    sug = ["Que apoios do Portugal 2030 estão abertos para PME?", "Como funciona o Interreg Espanha-Portugal?", "Que apoios há para empresas no Norte?"]
    ctx = '<script type="application/json" id="uaa-ctx">' + json.dumps({"sugeridas": sug}, ensure_ascii=False) + "</script>"
    body = f"""<section class="ap-hero"><div class="wrap"><div class="crumbs"><a href="/pt/">Início</a> › Apoios em Portugal</div>
<h1>Apoios e fundos europeus em Portugal</h1>
<p class="lead">Todos os avisos abertos do Portugal 2030: programas temáticos (COMPETE, Sustentável, Pessoas), programas regionais e Mar 2030, com prazo, dotação, fundos e os documentos oficiais. Atualizado todos os dias.</p>
<ul class="ap-stats"><li><b>{s["open"]}</b>avisos abertos</li><li><b>{s["companies"]}</b>para empresas</li><li><b>{eur(s["budget"])}</b>de dotação aberta</li><li><b>{s["closing7"]}</b>fecham em 7 dias</li><li><b>{s["soon"]}</b>abrem brevemente</li></ul></div></section>
<div class="wrap body">
<div class="ap-f"><label for="f-q">Pesquisar<input type="search" id="f-q" placeholder="p. ex. inovação, eficiência energética, pesca"></label>
<label for="f-para">Destinatários<select id="f-para"><option value="">Todos</option><option value="emp">Para empresas</option><option value="pub">Entidades públicas e outras</option></select></label>
<label for="f-reg">Região<select id="f-reg"><option value="">Todo o país</option>{"".join(f"<option>{r}</option>" for r in REGIONS)}</select></label>
<label for="f-prog">Programa<select id="f-prog"><option value="">Todos</option>{"".join(f"<option>{escape(p)}</option>" for p in progs)}</select></label>
<label for="f-fundo">Fundo<select id="f-fundo"><option value="">Todos</option>{"".join(f"<option>{escape(f)}</option>" for f in funds)}</select></label>
<label for="f-plazo">Prazo<select id="f-plazo"><option value="">Abertos</option><option value="15">Fecham em 15 dias</option><option value="60">Fecham em 60 dias</option><option value="soon">Abrem brevemente</option></select></label>
<label for="f-sort">Ordenar<select id="f-sort"><option value="fim">Fecho mais próximo</option><option value="dot">Maior dotação</option></select></label></div>
<div class="ap-bar"><h2 id="rt">Avisos abertos <span id="n">({len(op)})</span></h2><button class="ap-b" id="reset" type="button">Limpar filtros</button></div>
<div class="ap-list" id="list">{"".join(card_html(v, today) for v in op[:24])}</div><div class="ap-more"><button class="ap-b" id="more" type="button">Ver mais</button></div>
{hubs.paginate(doc, "/pt/apoios/", "Apoios em Portugal", [li(v) for v in idx], "pt", "ap-hero", '<a href="/pt/">Início</a> › <a href="/pt/apoios/">Apoios em Portugal</a>')}<p class="ap-src">Projetos com parceiros espanhóis? Veja o <a href="/pt/#interreg-es-pt">Interreg Espanha-Portugal (POCTEP)</a>. Concursos europeus: <a href="https://calls.ullswaterinvestments.com/">concursos da UE abertos</a>. Concursos públicos: <a href="https://tenders.ullswaterinvestments.com/country/pt/">concursos públicos em Portugal</a>. <a href="/pt/apoios/apoios.json">Dados em JSON</a>.</p>
{src_note}</div>{help_band}
<script>{{const DATA={data};const TODAY="{today}";
{JS}}}</script>"""
    doc("/pt/apoios/", f"Apoios e fundos europeus em Portugal ({len(op)} avisos abertos) | Ullswater Investments",
        f"Pesquisa nos {len(op)} avisos abertos do Portugal 2030 (COMPETE, Sustentável, Pessoas, programas regionais e Mar 2030): prazo, dotação, fundos e documentos oficiais. Atualizado diariamente.",
        body, [bc([("Início", "/pt/"), ("Apoios em Portugal", "/pt/apoios/")]),
               {"@context": "https://schema.org", "@type": "ItemList", "name": "Avisos abertos do Portugal 2030", "numberOfItems": len(op),
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": base + v["url"], "name": v["titulo"]} for i, v in enumerate(op[:100])]}], ctx)

    # ---- one page per notice
    for v in allv:
        x = cache["items"][v["codigo"]]
        closed, soon = v["estado"] == "fechado", v["estado"] == "brevemente"
        if v["fim"]:
            d = days_left(v["fim"], today)
            pz = f"Fechou a {fdate(v['fim'])}" if closed else f"Até {fdate(v['fim'])}" + ("" if soon else f" ({'hoje' if d == 0 else 'amanhã' if d == 1 else f'faltam {d} dias'})")
        else:
            pz = "Sem data de fecho"
        rows = [("Código do aviso", escape(v["codigo"])), ("Programa", "<br>".join(escape(p) for p in v["programas"])),
                ("Região", escape(v["regiao"])), ("Fundos", escape(", ".join(v["fundos"]) or "Não indicado")),
                ("Candidaturas", escape((f"De {fdate(v['inicio'])} " if v["inicio"] else "") + ("" if not v["fim"] else f"a {fdate(v['fim'])}") or pz)),
                ("Dotação", eur(v["dotacao"])), ("Destinatários (indicativo)", escape(v["para"]))]
        if x.get("decisao_dias"):
            rows.append(("Prazo médio de decisão", f"{x['decisao_dias']} dias úteis"))
        if x.get("territorial"):
            rows.append(("Instrumento territorial", escape(x["territorial"])))
        if x.get("objetivos"):
            rows.append(("Objetivos específicos", "<br>".join(escape(o) for o in x["objetivos"][:8])))
        if v["tipologias"]:
            rows.append(("Tipologias de operação", "<br>".join(escape(t) for t in v["tipologias"][:12])))
        docs = sorted(x.get("documentos") or [], key=lambda dd: (dd.get("tipo") != "Aviso", dd.get("nome") or ""))
        docs_html = ('<h2>Documentos oficiais</h2><ul class="ap-docs">' + "".join(
            f'<li><a href="{escape(dd["url"])}" rel="noopener nofollow">📄 {escape(dd["nome"] or "Documento")} <small>{escape(dd.get("tipo") or "")}</small></a></li>' for dd in docs[:20]) + "</ul>") if docs else ""
        main_doc = next((dd["url"] for dd in docs if dd.get("tipo") == "Aviso"), None)
        q = [f"Quem se pode candidatar ao aviso {v['codigo']}?", f"Que despesas são elegíveis no aviso {v['codigo']}?", "Ajudam-me a preparar a candidatura?"]
        ask = '<h2>Pergunte ao assistente</h2><div class="ap-ask">' + "".join(f'<button type="button" data-uaa-q="{escape(t)}">{escape(t)}</button>' for t in q) + "</div>"
        tags = "".join(f'<span class="ap-tag eu">{escape(f)}</span>' for f in v["fundos"]) + f'<span class="ap-tag{" co" if v["para"] != "Entidades públicas e outras" else ""}">{escape(v["para"])}</span>'
        body = (f'<section class="ap-hero"><div class="wrap"><div class="crumbs"><a href="/pt/">Início</a> › <a href="/pt/apoios/">Apoios em Portugal</a> › {escape(v["codigo"])}</div>'
                f'<h1 style="font-size:34px">{escape(v["titulo"])}</h1><p class="lead">{escape(v["programa"])} · {escape(v["regiao"])} · aviso {escape(v["codigo"])}</p></div></section>'
                f'<div class="wrap body"><div class="ap-doc"><div>'
                + ('<p class="ap-closed">O prazo deste aviso terminou. Veja os <a href="/pt/apoios/">avisos abertos</a> ou peça-nos para o avisar do próximo.</p>' if closed else "")
                + (f'<p class="ap-soon">Este aviso abre a {fdate(v["inicio"])}. Pode preparar já a candidatura.</p>' if soon else "")
                + f'<div class="ap-tags" style="margin-bottom:12px">{tags}</div><table class="ap-kv"><tbody>{"".join(f"<tr><th scope=row>{k}</th><td>{val}</td></tr>" for k, val in rows)}</tbody></table>'
                + docs_html + ask
                + f'<div class="ap-links" style="margin-top:18px"><a class="ap-b p" href="{escape(main_doc or AVISOS)}" rel="noopener nofollow">{"Aviso oficial (PDF)" if main_doc else "Avisos no portal Portugal 2030 ↗"}</a>'
                f'<a class="ap-b" href="{AVISOS}" target="_blank" rel="noopener">Portal Portugal 2030 ↗</a><a class="ap-b" href="https://balcaofundosue.pt/" target="_blank" rel="noopener">Balcão dos Fundos (candidatura) ↗</a></div>'
                + hubs.similar(v["url"], [li(w) for w in idx if w["programa"] == v["programa"]] + [li(w) for w in idx if w["programa"] != v["programa"]], "pt")
                + f'{src_note}</div>'
                f'<aside class="ap-side"><div class="ap-m">{"Estado" if closed else "Prazo"}</div><div class="big">{escape(fdate(v["fim"]) if v["fim"] else "Aberto")}</div>'
                f'<div class="ap-m">{escape(pz)}</div><div class="ap-m">Dotação</div><div class="big" style="font-size:22px">{eur(v["dotacao"])}</div>'
                f'<a class="ap-b p" href="{book}" target="_blank" rel="noopener">Ajudamos a preparar a candidatura</a><a class="ap-b" href="mailto:{email}?subject=Aviso%20{urllib.parse.quote(v["codigo"])}">{email}</a>'
                f'<a class="ap-b" href="/pt/apoios/">Mais apoios em Portugal</a></aside></div></div>{tail_js}')
        ctx = '<script type="application/json" id="uaa-ctx">' + json.dumps({"sugeridas": q}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        desc = f"Aviso {v['codigo']} do Portugal 2030: {v['titulo']}. {pz}. Dotação: {eur(v['dotacao'])}. Fundos: {', '.join(v['fundos']) or 'n.d.'}."[:300]
        doc(v["url"], f"{v['titulo'][:70]} ({v['codigo']}) | Apoios em Portugal · Ullswater", desc, body,
            [bc([("Início", "/pt/"), ("Apoios em Portugal", "/pt/apoios/"), (v["codigo"], v["url"])]), grant_ld(v, base)], ctx, noindex=not indexable(v))  # S-05, S-06

    (site_dir / "pt" / "apoios" / "apoios.json").write_text(json.dumps(
        {"updated": updated, "source": "Portugal 2030, avisos de abertura de candidaturas (portugal2030.pt)", "count": len(live),
         "notices": [{**v, "url": base + v["url"], "programas": v["programas"], "documentos": cache["items"][v["codigo"]].get("documentos", [])[:6]} for v in live]},
        ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"apoios_pt: {len(paths)} pages ({len(op)} open, {s['soon']} scheduled)")
    return paths


JS = r"""const $=id=>document.getElementById(id);const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const st={q:"",para:"",reg:"",prog:"",fundo:"",plazo:"",sort:"fim",shown:24};const M=["jan.","fev.","mar.","abr.","mai.","jun.","jul.","ago.","set.","out.","nov.","dez."];
const days=f=>Math.round((Date.parse(f)-Date.parse(TODAY))/864e5);const fdate=f=>{if(!f)return"Sem data";const[y,m,d]=f.split("-");return +d+" "+M[+m-1]+" "+y};
const eur=n=>!n?"Não indicado":n>=1e6?(n/1e6).toLocaleString("pt-PT",{maximumFractionDigits:1})+" M€":n>=1e3?Math.round(n/1e3).toLocaleString("pt-PT")+" mil €":Math.round(n).toLocaleString("pt-PT")+" €";
function ok(x){if(st.plazo==="soon"){if(x.estado!=="brevemente")return false}else{if(x.estado!=="aberto")return false;if(st.plazo&&(!x.fim||days(x.fim)>+st.plazo))return false}
if(st.para==="emp"&&x.para==="Entidades públicas e outras")return false;if(st.para==="pub"&&x.para==="Empresas")return false;
if(st.reg&&x.regiao!==st.reg&&x.regiao!=="Todo o país")return false;if(st.prog&&x.programa!==st.prog)return false;if(st.fundo&&!x.fundos.includes(st.fundo))return false;
if(st.q){const h=(x.titulo+" "+x.codigo+" "+x.programa+" "+x.tipologias.join(" ")).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"");
if(!st.q.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").split(/\s+/).every(w=>h.includes(w)))return false}return true}
function pl(x){if(x.estado==="brevemente")return`<b>Abre a ${fdate(x.inicio)}</b>Brevemente`;if(!x.fim)return"<b>Aberto</b>Sem data de fecho";const d=days(x.fim);
return`<b class="${d<=15?"ap-urg":""}">${d===0?"Fecha hoje":d===1?"Fecha amanhã":"Faltam "+d+" dias"}</b>${fdate(x.fim)}`}
function card(x){return`<article class="ap-c"><h3><a href="${x.url}">${esc(x.titulo)}</a></h3><div class="ap-m">${esc(x.programa)} · ${esc(x.regiao)} · ${esc(x.codigo)}</div>
<div class="ap-tags">${x.fundos.map(f=>`<span class="ap-tag eu">${esc(f)}</span>`).join("")}<span class="ap-tag${x.para!=="Entidades públicas e outras"?" co":""}">${esc(x.para)}</span></div>
<div class="ap-fx"><div>${pl(x)}</div><div><b>${eur(x.dotacao)}</b>Dotação</div><div><b>${esc((x.tipologias[0]||"—").slice(0,40))}</b>Tipologia</div></div>
<div class="ap-links"><a class="ap-b" href="${x.url}">Ver ficha</a></div></article>`}
function render(){const r=DATA.filter(ok);r.sort((a,b)=>st.sort==="dot"?(b.dotacao||0)-(a.dotacao||0):(a.fim||"9999").localeCompare(b.fim||"9999"));
$("n").textContent="("+r.length+")";$("rt").firstChild.textContent=st.plazo==="soon"?"Avisos que abrem brevemente ":"Avisos abertos ";
$("list").innerHTML=r.length?r.slice(0,st.shown).map(card).join(""):`<div class="ap-empty">Não há avisos com estes filtros. Experimente retirar algum.</div>`;
$("more").style.display=r.length>st.shown?"":"none";$("more").textContent=`Ver mais (${Math.max(0,r.length-st.shown)} restantes)`}
const bind=(id,k,ev="change")=>$(id).addEventListener(ev,e=>{st[k]=e.target.value;st.shown=24;render()});
bind("f-q","q","input");bind("f-para","para");bind("f-reg","reg");bind("f-prog","prog");bind("f-fundo","fundo");bind("f-plazo","plazo");bind("f-sort","sort");
$("more").addEventListener("click",()=>{st.shown+=24;render()});
$("reset").addEventListener("click",()=>{Object.assign(st,{q:"",para:"",reg:"",prog:"",fundo:"",plazo:"",sort:"fim",shown:24});["f-q","f-para","f-reg","f-prog","f-fundo","f-plazo"].forEach(i=>$(i).value="");$("f-sort").value="fim";render()});
render();"""
