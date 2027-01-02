"""Crawlable lists for the programmatic grant pages (SEO audit Dec 2026, S-05 and S-07).

The search pages of /es/ayudas/, /it/agevolazioni/ and /pt/apoios/ show 24 cards in HTML and the rest with JavaScript,
so most fichas had no <a href> path from the home page. These helpers add:
- a full list of the indexable fichas of a hub, 50 per page, with classic HTML pagination (/hub/2/, /hub/3/…) and links
  from page 1 to every other page;
- «similar grants»: 5 links from each ficha to indexable fichas of the same region or programme.
"""
from html import escape

PER_PAGE = 50
MIN_WORDS = 120  # S-05: own text (AI ficha or official description) a ficha needs to be indexable
MIN_WORDS_PT = 15  # Portugal 2030 publishes no description, see apoios_pt.py

L = {
    "es": {"all": "Todas las ayudas indexadas", "page": "Página", "of": "de", "pages": "Páginas", "prev": "Anterior", "next": "Siguiente",
           "similar": "Ayudas similares", "list": "Listado"},
    "it": {"all": "Elenco completo delle agevolazioni", "page": "Pagina", "of": "di", "pages": "Pagine", "prev": "Precedente", "next": "Successiva",
           "similar": "Agevolazioni simili", "list": "Elenco"},
    "pt": {"all": "Lista completa dos avisos", "page": "Página", "of": "de", "pages": "Páginas", "prev": "Anterior", "next": "Seguinte",
           "similar": "Apoios semelhantes", "list": "Lista"},
}
CSS = (".hb-list{columns:2;column-gap:32px;margin:8px 0 16px;padding-left:18px}.hb-list li{break-inside:avoid;margin:0 0 8px;line-height:1.35}"
       ".hb-list small{display:block;color:#5b6575}.hb-pag{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 24px}.hb-pag a,.hb-pag span{padding:4px 10px;"
       "border:1px solid #d5dbe5;border-radius:6px;text-decoration:none}.hb-pag [aria-current]{background:#0b2545;color:#fff;border-color:#0b2545}"
       "@media(max-width:700px){.hb-list{columns:1}}")


def _ul(items):
    return '<ul class="hb-list">' + "".join(f'<li><a href="{escape(u)}">{escape(t)}</a>' + (f"<small>{escape(m)}</small>" if m else "") + "</li>"
                                            for u, t, m in items) + "</ul>"


def _pager(hub, n, cur, lang):
    t = L[lang]
    out = []
    if cur > 1:
        out.append(f'<a href="{hub if cur == 2 else f"{hub}{cur - 1}/"}" rel="prev">‹ {t["prev"]}</a>')
    for i in range(1, n + 1):
        href = hub if i == 1 else f"{hub}{i}/"
        out.append(f'<span aria-current="page">{i}</span>' if i == cur else f'<a href="{href}">{i}</a>')
    if cur < n:
        out.append(f'<a href="{hub}{cur + 1}/" rel="next">{t["next"]} ›</a>')
    return f'<nav class="hb-pag" aria-label="{t["pages"]}">' + "".join(out) + "</nav>"


def paginate(doc, hub, hub_name, items, lang, hero_cls, crumbs_html):
    """items: [(url, title, meta)] of indexable fichas. Writes hub/2/, hub/3/… with doc(path, title, desc, body, lds)
    and returns the HTML block for page 1 (first 50 links + links to every other page)."""
    if not items:
        return ""
    t = L[lang]
    pages = [items[i:i + PER_PAGE] for i in range(0, len(items), PER_PAGE)]
    n = len(pages)
    for i, chunk in enumerate(pages[1:], start=2):
        body = (f'<style>{CSS}</style><section class="{hero_cls}"><div class="wrap"><div class="crumbs">{crumbs_html} › {t["page"]} {i}</div>'
                f'<h1>{escape(hub_name)}: {t["list"].lower()} ({t["page"].lower()} {i} {t["of"]} {n})</h1></div></section>'
                f'<div class="wrap body">{_ul(chunk)}{_pager(hub, n, i, lang)}</div>')
        doc(f"{hub}{i}/", f"{hub_name} · {t['page']} {i} {t['of']} {n} | Ullswater Investments",
            f"{hub_name}: {t['list'].lower()} {(i - 1) * PER_PAGE + 1}–{(i - 1) * PER_PAGE + len(chunk)} {t['of']} {len(items)}.", body, [])
    return (f'<style>{CSS}</style><section aria-labelledby="hb-all"><h2 id="hb-all">{t["all"]} ({len(items)})</h2>'
            + _ul(pages[0]) + (_pager(hub, n, 1, lang) if n > 1 else "") + "</section>")


def similar(cur_url, pool, lang, n=5):
    """HTML block with up to n links from `pool` ([(url, title, meta)], best first), skipping the page itself."""
    picks = [x for x in pool if x[0] != cur_url][:n]
    if not picks:
        return ""
    return f'<section aria-labelledby="hb-sim"><h2 id="hb-sim">{L[lang]["similar"]}</h2>{_ul(picks)}</section>'
