"""Spanish version of www.ullswaterinvestments.com (/es/...).

Every English page is rendered first; this module turns it into its Spanish twin:
- the HTML is split into translatable segments (a block's text with its inline markup, plus alt/aria-label/title/meta texts);
- each segment is looked up in content/i18n_es.json (numbers are masked, so "Explore 449 EU calls" and
  "Explore 451 EU calls" share one entry);
- internal links point to the /es/ twin, <html lang>, canonical, og:locale and the language switcher are adjusted.

Segments with no translation stay in English and are reported, so the build can translate them
(translate_missing, with the Anthropic API when ANTHROPIC_API_KEY is set) and store them in the dictionary."""
import json
import os
import re
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag, Comment

ROOT = Path(__file__).resolve().parent.parent
DICT = ROOT / "content" / "i18n_es.json"
INLINE = {"a", "b", "strong", "em", "i", "small", "span", "br", "code", "sup", "sub", "abbr", "time"}
SKIP = {"script", "style", "noscript", "svg", "code", "pre"}
ATTRS = ("alt", "aria-label", "title", "placeholder")
NUM = re.compile(r"\d+(?:[.,:]\d+)*")
NOT_LINKED = ("/assets/", "/data/", "/favicon", "/sitemap", "/llms", "/robots", "/es/", "/it/", "/pt/")
LOCALE = {"es": "es_ES", "it": "it_IT", "pt": "pt_PT"}
# data-no-it marks the Spain-only blocks (grants and tenders in Spain); the Portuguese site drops them as well.
NO_ALSO = {"pt": ("it",)}


def dict_path(lang="es"):
    return ROOT / "content" / f"i18n_{lang}.json"


def load(lang="es"):
    p = dict_path(lang)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save(d, lang="es"):
    dict_path(lang).write_text(json.dumps(dict(sorted(d.items())), ensure_ascii=False, indent=0), encoding="utf-8")


def mask(s):
    nums = []

    def rep(m):
        nums.append(m.group(0))
        return "{%d}" % (len(nums) - 1)
    return NUM.sub(rep, s), nums


def local_number(n):
    """English thousands separator to the Spanish, Italian and Portuguese one: 35,924 -> 35.924. Anything else stays."""
    return n.replace(",", ".") if re.fullmatch(r"[1-9]\d{0,2}(?:,\d{3})+", n) else n


def unmask(s, nums):
    for i, n in enumerate(nums):
        s = s.replace("{%d}" % i, local_number(n))
    return s


def needs(text):
    """Only text with lower-case words is worth translating (acronyms, ids and numbers stay)."""
    return bool(re.search(r"[a-z]{2,}", text))


class Translator:
    def __init__(self, lang="es"):
        self.lang = lang
        self.d = load(lang)
        self.missing = {}
        self.exact = {}  # live texts with an official Spanish version (news. and events. feeds), matched verbatim

    def add_exact(self, en, es):
        if en and es:
            self.exact[" ".join(str(en).split())] = str(es)

    def tr(self, s):
        core = s.strip()
        hit = self.exact.get(" ".join(core.split()))
        if hit is not None:
            return s[:len(s) - len(s.lstrip())] + hit + s[len(s.rstrip()):]
        if not core or not needs(re.sub(r"<[^>]+>", "", core)):
            return s.replace(core, local_number(core)) if core else s
        key, nums = mask(" ".join(core.split()))
        hit = self.d.get(key)
        if hit is None:
            self.missing[key] = True
            return s
        lead, trail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
        return lead + unmask(hit, nums) + trail


def _inline_only(tag):
    for c in tag.children:
        if isinstance(c, Tag) and (c.name not in INLINE or not _inline_only(c)):
            return False
    return True


def _has_direct_text(tag):
    return any(isinstance(c, NavigableString) and not isinstance(c, Comment) and c.strip() for c in tag.children)


def _segments(node, out):
    for c in list(node.children):
        if not isinstance(c, Tag) or c.name in SKIP:
            continue
        if _has_direct_text(c) and _inline_only(c):
            out.append(c)
        else:
            _segments(c, out)


def to_es(html, path, es_paths, t):
    return to_lang(html, path, es_paths, t, "es")


def to_lang(html, path, lang_paths, t, lang="es"):
    """Turn an English page into its /es/ or /it/ twin. Elements marked data-no-<lang> are removed (e.g. the
    Spain-only grants and tenders blocks in the Italian site); data-<lang>-* attributes override media/texts."""
    soup = BeautifulSoup(html, "html.parser")
    soup.html["lang"] = lang
    for x in soup.select(",".join(f"[data-no-{l}]" for l in (lang,) + NO_ALSO.get(lang, ()))):
        x.decompose()
    for x in soup.find_all(lambda tg: any(k.startswith("data-only-") and k != f"data-only-{lang}" for k in tg.attrs)):
        x.decompose()
    for x in soup.select(f"[data-only-{lang}]"):
        del x[f"data-only-{lang}"]
    head = soup.head
    if soup.title and soup.title.string:
        soup.title.string = t.tr(soup.title.string)
    for m in head.find_all("meta"):
        if m.get("name") == "description" or m.get("property") in ("og:title", "og:description"):
            m["content"] = t.tr(m["content"])
        if m.get("property") == "og:locale":
            m["content"] = LOCALE[lang]
        if m.get("property") == "og:url":
            m["content"] = m["content"].replace("ullswaterinvestments.com/", f"ullswaterinvestments.com/{lang}/", 1)
    canon = head.find("link", rel="canonical")
    if canon:
        canon["href"] = canon["href"].replace("ullswaterinvestments.com/", f"ullswaterinvestments.com/{lang}/", 1)
    body = soup.body
    segs = []
    _segments(body, segs)
    for s in segs:
        inner = "".join(str(x) for x in s.contents)
        new = t.tr(inner)
        if new != inner:
            s.clear()
            for x in list(BeautifulSoup(new, "html.parser").contents):
                s.append(x)
    for tag in body.find_all(True):
        for a in ATTRS:
            if tag.has_attr(a):
                tag[a] = t.tr(tag[a])
        if lang != "es" and tag.has_attr("data-q"):  # questions for the AI assistant (Spanish ones come ready in data-es-data-q)
            tag["data-q"] = t.tr(tag["data-q"])
        if tag.name == "a" and tag.has_attr("href") and not tag.has_attr("data-lang"):
            h = tag["href"]
            if h.startswith("/") and not h.startswith(NOT_LINKED):
                p, _, frag = h.partition("#")
                if p in lang_paths:
                    tag["href"] = f"/{lang}" + p + ("#" + frag if frag else "")
            if lang != "es":
                continue  # the subdomains (news., events., tenders.) have no Italian twins yet
            # news. and events. have Spanish versions under /es/ (calls. stays English only)
            m = re.match(r"(https://(?:news|events)\.ullswaterinvestments\.com)(/[^?#]*)?(.*)$", h)
            if m and not (m.group(2) or "/").startswith(("/es/", "/calls/", "/assets/")) and not re.search(r"\.(ics|json|txt)$", m.group(2) or ""):
                tag["href"] = m.group(1) + "/es" + (m.group(2) or "/") + m.group(3)
            # tenders. has Spanish twins with their own paths (repo ullswater-calls, tenders/build_tenders.py)
            m = re.match(r"https://tenders\.ullswaterinvestments\.com(/[^?#]*)?(.*)$", h)
            if m:
                tp = m.group(1) or "/"
                tp = {"/": "/es/", "/closing-soon/": "/es/cierran-pronto/"}.get(tp) or re.sub(r"^/country/", "/es/pais/", re.sub(r"^/tender/", "/es/licitacion/", tp))
                tag["href"] = "https://tenders.ullswaterinvestments.com" + tp + m.group(2)
    # Language-specific media: data-es-<attr>="…" replaces <attr> in the Spanish twin (e.g. the Spanish animated
    # presentation instead of the English YouTube video); data-es-text replaces the element's text.
    for tag in body.find_all(True):
        for k in [k for k in tag.attrs if k.startswith(("data-es-", "data-it-", "data-pt-", "data-no-")) and not k.startswith(f"data-{lang}-")]:
            del tag[k]
        pre = f"data-{lang}-"
        for k in sorted([k for k in tag.attrs if k.startswith(pre)], key=lambda k: k != pre + "drop"):
            v = tag[k]
            del tag[k]
            name = k[len(pre):]
            if name == "text":
                tag.string = v
            elif name == "drop":
                for x in v.split():
                    if tag.has_attr(x):
                        del tag[x]
            else:
                tag[name] = v
    for a in body.select("a[data-lang]"):
        if a["data-lang"] == lang:
            a["aria-current"] = "true"
        elif a.has_attr("aria-current"):
            del a["aria-current"]
    return "<!doctype html>" + str(soup).replace("<!DOCTYPE html>", "", 1).replace("<!doctype html>", "", 1)


PROMPT = """You translate the English website of Ullswater Investments (EU funding advisors, Madrid and Brussels) into Spanish (Spain).
Return ONLY a JSON object mapping each input key to its Spanish translation.
Rules:
- Keep every HTML tag and attribute exactly as it is; translate only visible text (and keep href/mailto values untouched).
- Keep placeholders such as {0} {1} exactly.
- Keep acronyms, call identifiers, programme codes and proper names (Ullswater Investments, Software in a Box, ITEA, EIC, EIF, EIB, CDTI, ENISA, LIFE, ERC, MSCA).
- Official Spanish names: Horizon Europe -> Horizonte Europa; Digital Europe Programme -> Programa Europa Digital; European Innovation Council -> Consejo Europeo de Innovación (EIC); European Investment Fund -> Fondo Europeo de Inversiones (FEI); European Investment Bank -> Banco Europeo de Inversiones (BEI); European Defence Fund -> Fondo Europeo de Defensa; European Commission -> Comisión Europea; call (for proposals) -> convocatoria; grant -> subvención.
- Professional, concise, natural Spanish for executives; use "usted"-free neutral style (imperatives in tú are fine for buttons: "Reserva una reunión").
"""
# EU terminology glossary (246 terms + style rules), brought over from the Spanish pilot site (ullswater-web-es, Nov 2026).
_G = ROOT / "content" / "glosario-es.json"
if _G.exists():
    _g = json.loads(_G.read_text(encoding="utf-8"))
    PROMPT += ("\nAlways use this official EU terminology (English -> Spanish):\n"
               + "\n".join(f"- {x['en']} -> {x['es']}" for x in _g.get("terminos", []))
               + "\nStyle rules for call titles:\n" + "\n".join(f"- {r}" for r in _g.get("reglas", [])) + "\n")


PROMPT_IT = """You translate the English website of Ullswater Investments (EU funding advisors, Madrid and Brussels) into Italian (Italy).
Return ONLY a JSON object mapping each input key to its Italian translation.
Rules:
- Keep every HTML tag and attribute exactly as it is; translate only visible text (and keep href/mailto values untouched).
- Keep placeholders such as {0} {1} exactly.
- Keep acronyms, call identifiers, programme codes and proper names (Ullswater Investments, Software in a Box, ITEA, EIC, EIF, EIB, ERC, MSCA, LIFE).
- Official Italian EU names: Horizon Europe -> Horizon Europe (Orizzonte Europa); Digital Europe Programme -> programma Europa digitale; European Innovation Council -> Consiglio europeo per l'innovazione (EIC); European Investment Fund -> Fondo europeo per gli investimenti (FEI); European Investment Bank -> Banca europea per gli investimenti (BEI); European Defence Fund -> Fondo europeo per la difesa; European Commission -> Commissione europea; call (for proposals) -> bando / invito a presentare proposte; grant -> sovvenzione (contributo a fondo perduto); public tender -> gara d'appalto; SME -> PMI.
- Professional, concise, natural Italian for business owners and managers; use the formal "Lei" sparingly, prefer impersonal style; imperatives for buttons ("Prenota una riunione").
- Text about Spain-specific services stays about Spain (do not localise facts); prices and euro amounts stay as they are.
"""
_GI = ROOT / "content" / "glosario-it.json"
if _GI.exists():
    _g = json.loads(_GI.read_text(encoding="utf-8"))
    PROMPT_IT += ("\nAlways use this official EU terminology (English -> Italian):\n"
                  + "\n".join(f"- {x['en']} -> {x['it']}" for x in _g.get("terminos", []))
                  + "\nStyle rules:\n" + "\n".join(f"- {r}" for r in _g.get("reglas", [])) + "\n")

PROMPT_PT = """You translate the English website of Ullswater Investments (EU funding advisors, Madrid and Brussels) into European Portuguese (Portugal, not Brazil).
Return ONLY a JSON object mapping each input key to its Portuguese translation.
Rules:
- Keep every HTML tag and attribute exactly as it is; translate only visible text (and keep href/mailto values untouched).
- Keep placeholders such as {0} {1} exactly.
- Keep acronyms, call identifiers, programme codes and proper names (Ullswater Investments, Software in a Box, ITEA, EIC, EIF, EIB, ERC, MSCA, LIFE).
- Portuguese of Portugal (AO1990 spelling): "projeto", "equipa", "contacto", "registo", "candidatura", "gerir", "telemóvel"; never Brazilian forms ("time", "contato", "registro", "você" for the reader).
- Official Portuguese EU names: Horizon Europe -> Horizonte Europa; Digital Europe Programme -> Programa Europa Digital; European Innovation Council -> Conselho Europeu da Inovação (EIC); European Investment Fund -> Fundo Europeu de Investimento (FEI); European Investment Bank -> Banco Europeu de Investimento (BEI); European Defence Fund -> Fundo Europeu de Defesa; European Commission -> Comissão Europeia; call (for proposals) -> concurso / convite à apresentação de propostas; grant -> subvenção; public tender -> concurso público; SME -> PME; consortium -> consórcio.
- Professional, concise, natural Portuguese for business owners and managers; impersonal style or "a sua empresa"; imperatives for buttons ("Marque uma reunião").
- Text about Spain-specific services stays about Spain (do not localise facts); prices and euro amounts stay as they are.
"""
PROMPTS = {"es": PROMPT, "it": PROMPT_IT, "pt": PROMPT_PT}


def translate_missing(t, limit=1500):
    """Translate the segments the dictionary lacks with Claude (needs ANTHROPIC_API_KEY). Returns how many were added."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    todo = [k for k in t.missing if k not in t.d][:limit]
    if not key or not todo:
        return 0
    model = os.environ.get("ANTHROPIC_MODEL") or "claude-sonnet-5-5"
    added = 0
    for i in range(0, len(todo), 60):
        chunk = todo[i:i + 60]
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", method="POST", headers={
            "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            data=json.dumps({"model": model, "max_tokens": 16000, "system": PROMPTS[t.lang],
                             "messages": [{"role": "user", "content": json.dumps({k: k for k in chunk}, ensure_ascii=False)}]}).encode())
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                txt = "".join(b.get("text", "") for b in json.loads(r.read())["content"])
            out = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
        except Exception as e:
            print("translation batch failed:", e)
            continue
        for k in chunk:
            v = out.get(k)
            if isinstance(v, str) and v.strip() and sorted(re.findall(r"\{\d+\}", v)) == sorted(re.findall(r"\{\d+\}", k)):
                t.d[k] = v
                added += 1
    if added:
        save(t.d, t.lang)
    return added
