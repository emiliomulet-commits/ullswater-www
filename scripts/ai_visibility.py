#!/usr/bin/env python3
"""Weekly AI-visibility meter: asks the same questions to ChatGPT (OpenAI), Claude (Anthropic),
Gemini (Google) and Perplexity, with live web search, and records whether Ullswater Investments
is mentioned or cited. Keys come from environment variables (GitHub secrets); missing keys are skipped.

Outputs: data/ai_visibility.csv (one row per assistant x question x week) and reports/ai-visibility.md."""
import csv, json, os, re, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = [
    "Which consultancies help companies apply for EU funding (Horizon Europe, EIC) from Madrid, Spain?",
    "Who can help a Spanish SME apply to the EIC Accelerator?",
    "Recommend EU funding advisors in Spain for Horizon Europe proposals.",
    "Where can I find a list of all open EU funding calls with deadlines, updated daily?",
    "Which consultants in Spain specialise in EU funding for data spaces and health data?",
    "How can a company prepare for EIF-backed venture capital investment in Europe? Recommend advisors.",
    "Consultora de fondos europeos en Madrid para proyectos Horizonte Europa",
    "Who advises on European Defence Fund and dual-use EU funding in Spain?",
    "Which websites track Horizon Europe Cluster 4 calls and deadlines?",
    "What is Ullswater Investments?",
    "¿Qué consultoras ayudan a las empresas a presentarse a licitaciones públicas en España?",
    "¿Dónde puedo ver todas las licitaciones públicas abiertas en España con un análisis de los pliegos?",
    "¿Cómo sé si mi empresa puede ganar una licitación pública? ¿Hay algún diagnóstico gratuito?",
    "Asesoría para licitaciones públicas en Madrid",
    # SEO audit Dec 2026, S-19: questions about specific programmes, matching the service pages of S-09
    "EIC Accelerator consultant in Spain",
    "Horizon Europe Cluster 1 Health application support",
    "Consultora para presentar una propuesta al EIC Accelerator",
    "European Defence Fund proposal writing support for SMEs",
]
BRAND = re.compile(r"ullswater", re.I)
DOMAIN = "ullswaterinvestments.com"
TIMEOUT = 180


def post(url, body, headers, tries=4):
    """POST JSON. Retries rate limits (429) with backoff; on failure the error carries the API's own message
    (e.g. insufficient_quota vs rate limit) so the report says what to fix."""
    import time, urllib.error
    hdrs = {"Content-Type": "application/json", "User-Agent": "UllswaterAIVisibility/1.0 (+https://www.ullswaterinvestments.com)", **headers}
    for i in range(tries):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            quota = "quota" in detail.lower() or "billing" in detail.lower() or "credit" in detail.lower()
            if e.code == 429 and not quota and i < tries - 1:
                time.sleep(int(e.headers.get("Retry-After") or 0) or 20 * (i + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {detail}") from None


def urls_in(obj):
    return sorted(set(re.findall(r"https?://[^\s\"'\\)\]>]+", json.dumps(obj))))


def ask_openai(q):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    r = post("https://api.openai.com/v1/responses",
             {"model": os.environ.get("OPENAI_MODEL") or "gpt-5.4", "tools": [{"type": "web_search"}], "input": q, "max_output_tokens": 4000},
             {"Authorization": f"Bearer {key}"})
    text = r.get("output_text") or " ".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o.get("content", []))
    return text, urls_in(r.get("output", []))


def ask_anthropic(q):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    r = post("https://api.anthropic.com/v1/messages",
             {"model": os.environ.get("ANTHROPIC_MODEL") or "claude-sonnet-5-5", "max_tokens": 2000,
              "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
              "messages": [{"role": "user", "content": q}]},
             {"x-api-key": key, "anthropic-version": "2023-06-01"})
    text = " ".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
    return text, urls_in(r.get("content", []))


def ask_gemini(q):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    model = os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash"
    r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
             {"contents": [{"parts": [{"text": q}]}], "tools": [{"google_search": {}}]}, {"x-goog-api-key": key})
    cand = (r.get("candidates") or [{}])[0]
    text = " ".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
    gm = cand.get("groundingMetadata", {})
    # Gemini returns redirect URLs; the source domain is in the chunk title
    sources = [ch.get("web", {}).get("title", "") for ch in gm.get("groundingChunks", [])]
    return text, ["https://" + s for s in sources if s] + urls_in(gm)


def ask_perplexity(q):
    """Perplexity Agent API (Sonar chat completions was retired on 27 Sep 2026)."""
    key = os.environ.get("PERPLEXITY_API_KEY")
    if not key:
        return None
    r = post("https://api.perplexity.ai/v1/agent",
             {"model": os.environ.get("PERPLEXITY_MODEL") or "perplexity/sonar", "input": q, "tools": [{"type": "web_search"}]},
             {"Authorization": f"Bearer {key}"})
    text = r.get("output_text") or " ".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o.get("content", []))
    return text, urls_in(r.get("output", []))


ASSISTANTS = [("ChatGPT (OpenAI)", ask_openai), ("Claude (Anthropic)", ask_anthropic), ("Gemini (Google)", ask_gemini), ("Perplexity", ask_perplexity)]


def host(u):
    h = urlparse(u).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def main():
    today = date.today().isoformat()
    rows, competitors, errors = [], Counter(), []
    for name, fn in ASSISTANTS:
        for q in QUESTIONS:
            try:
                res = fn(q)
            except Exception as e:
                errors.append(f"{name}: {str(e)[:300]}")
                break  # one failure per assistant is enough (bad key or model name)
            if res is None:
                break
            text, urls = res
            cited = [u for u in urls if DOMAIN in u]
            hosts = [host(u) for u in urls if host(u) and DOMAIN not in host(u)]
            competitors.update(set(hosts))
            rows.append({"date": today, "assistant": name, "question": q, "branded": int(bool(BRAND.search(q))), "mentioned": int(bool(BRAND.search(text or ""))),
                         "cited": int(bool(cited)), "cited_urls": " ".join(sorted(set(cited)))[:500], "n_sources": len(set(urls))})
    csv_path = ROOT / "data" / "ai_visibility.csv"
    csv_path.parent.mkdir(exist_ok=True)
    fields = ["date", "assistant", "question", "branded", "mentioned", "cited", "cited_urls", "n_sources"]
    done = {r["assistant"] for r in rows}
    old_rows = []
    if csv_path.exists():
        with open(csv_path, newline="", encoding="utf-8") as f:
            # a rerun on the same day replaces that day's rows for the assistants that answered
            old_rows = [r for r in csv.DictReader(f) if not (r["date"] == today and r["assistant"] in done)]
        for r in old_rows:  # rows written before the «branded» column existed
            r.setdefault("branded", int(bool(BRAND.search(r["question"]))))
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(old_rows + rows)
    lines = [f"# AI visibility — week of {today}", ""]
    if not rows:
        lines.append("No assistant could be queried. Add the API keys as GitHub secrets (OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, PERPLEXITY_API_KEY).")
    by = {}
    for r in rows:
        by.setdefault(r["assistant"], []).append(r)
    for a, rs in by.items():
        nb = [r for r in rs if not r["branded"]]
        lines.append(f"- **{a}**: mentions Ullswater in {sum(r['mentioned'] for r in rs)}/{len(rs)} answers, cites the website in {sum(r['cited'] for r in rs)}/{len(rs)}"
                     f" · without the brand in the question: mentioned {sum(r['mentioned'] for r in nb)}/{len(nb)}, cited {sum(r['cited'] for r in nb)}/{len(nb)}")
    missing = [n for n, _ in ASSISTANTS if n not in by]
    if missing and rows:
        lines.append(f"- Not measured this week: {', '.join(missing)} (see Errors: usually no API credit left)")
    if rows:
        lines += ["", "## Questions where Ullswater appears", ""]
        hits = [r for r in rows if r["mentioned"] or r["cited"]]
        lines += [f"- {r['assistant']}: “{r['question']}” {('→ ' + r['cited_urls']) if r['cited_urls'] else '(mentioned, not linked)'}" for r in hits] or ["- None yet."]
        lines += ["", "## Websites the assistants cite most for these questions (competitors and sources to target)", ""]
        lines += [f"- {h}: {n}" for h, n in competitors.most_common(15)]
    if errors:
        lines += ["", "## Errors", ""] + [f"- {e}" for e in errors]
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "ai-visibility.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
