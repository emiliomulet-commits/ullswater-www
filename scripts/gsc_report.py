#!/usr/bin/env python3
"""Weekly Google Search Console report for sc-domain:ullswaterinvestments.com (read-only).
Needs the GitHub secret GSC_SERVICE_ACCOUNT_JSON: the JSON key of a Google Cloud service account
that has been added as a (restricted) user of the Search Console property.
Writes reports/search-console.md and, every week, the full history the Search Console interface cannot export
(SEO audit Dec 2026, S-17): data/gsc/<dimension>/<week>.csv for query+page, page, country and device (all rows, paginated),
and data/gsc/inspection.csv with the index status of the key URLs (URL Inspection API)."""
import csv, json, os, sys, urllib.parse, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "sc-domain:ullswaterinvestments.com"
OUT = ROOT / "reports" / "search-console.md"


def token(sa):
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    creds = service_account.Credentials.from_service_account_info(sa, scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
    creds.refresh(Request())
    return creds.token


def api(tok, path, body=None):
    url = "https://www.googleapis.com/webmasters/v3/sites/" + urllib.parse.quote(SITE, safe="") + path
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


KEY_URLS = ["https://www.ullswaterinvestments.com/", "https://www.ullswaterinvestments.com/es/", "https://www.ullswaterinvestments.com/about/",
            "https://www.ullswaterinvestments.com/eu-fund-matching/", "https://www.ullswaterinvestments.com/investment-readiness/",
            "https://www.ullswaterinvestments.com/tender-readiness/", "https://www.ullswaterinvestments.com/guides/",
            "https://www.ullswaterinvestments.com/guides/horizon-europe-cluster-1-health/", "https://www.ullswaterinvestments.com/guides/european-innovation-council-eic/",
            "https://www.ullswaterinvestments.com/es/ayudas/", "https://www.ullswaterinvestments.com/it/agevolazioni/", "https://www.ullswaterinvestments.com/pt/apoios/",
            "https://calls.ullswaterinvestments.com/", "https://tenders.ullswaterinvestments.com/", "https://news.ullswaterinvestments.com/"]


def query_all(tok, start, end, dims):
    """Every row for these dimensions (the API returns at most 25,000 per request: page with startRow)."""
    rows, start_row = [], 0
    while True:
        got = api(tok, "/searchAnalytics/query", {"startDate": start, "endDate": end, "dimensions": dims, "rowLimit": 25000,
                                                  "startRow": start_row, "dataState": "final"}).get("rows", [])
        rows += got
        if len(got) < 25000:
            return rows
        start_row += 25000


def save_history(tok, start, end):
    """One CSV per dimension set and week, with the host of each page so www, calls, tenders… can be told apart."""
    out_dir = ROOT / "data" / "gsc"
    sets = {"query-page": ["query", "page"], "page": ["page"], "country": ["country"], "device": ["device"]}
    counts = {}
    for name, dims in sets.items():
        rows = query_all(tok, start.isoformat(), end.isoformat(), dims)
        f = out_dir / name / f"{start.isoformat()}.csv"
        f.parent.mkdir(parents=True, exist_ok=True)
        with open(f, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["week_start", "week_end"] + dims + (["host"] if "page" in dims else []) + ["clicks", "impressions", "ctr", "position"])
            for r in rows:
                k = r["keys"]
                extra = [urllib.parse.urlparse(k[dims.index("page")]).netloc] if "page" in dims else []
                w.writerow([start.isoformat(), end.isoformat()] + k + extra + [int(r["clicks"]), int(r["impressions"]), round(r["ctr"], 4), round(r["position"], 1)])
        counts[name] = len(rows)
    return counts


def inspect(tok, urls):
    """Index status of a few key URLs (URL Inspection API: 2,000 requests a day per property, we use 15 a week)."""
    f = ROOT / "data" / "gsc" / "inspection.csv"
    new = not f.exists()
    today = date.today().isoformat()
    out = []
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["date", "url", "verdict", "coverage", "last_crawl", "google_canonical"])
        for u in urls:
            req = urllib.request.Request("https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                                         data=json.dumps({"inspectionUrl": u, "siteUrl": SITE}).encode(),
                                         headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    res = json.loads(r.read().decode()).get("inspectionResult", {}).get("indexStatusResult", {})
            except Exception as e:  # noqa: BLE001
                res = {"verdict": "ERROR", "coverageState": str(e)[:120]}
            row = [today, u, res.get("verdict", ""), res.get("coverageState", ""), (res.get("lastCrawlTime") or "")[:10], res.get("googleCanonical", "")]
            w.writerow(row)
            out.append(row)
    return out


def query(tok, start, end, dims, limit=15):
    return api(tok, "/searchAnalytics/query", {"startDate": start, "endDate": end, "dimensions": dims, "rowLimit": limit}).get("rows", [])


def main():
    OUT.parent.mkdir(exist_ok=True)
    raw = os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if not raw:
        OUT.write_text("# Search Console\n\nNot configured yet: add the GitHub secret GSC_SERVICE_ACCOUNT_JSON (see README).\n", encoding="utf-8")
        print("GSC not configured; skipping")
        return
    tok = token(json.loads(raw))
    end = date.today() - timedelta(days=3)  # Search Console data lags ~2-3 days
    start, pstart, pend = end - timedelta(days=6), end - timedelta(days=13), end - timedelta(days=7)

    def totals(s, e):
        rows = query(tok, s.isoformat(), e.isoformat(), [], 1)
        r = rows[0] if rows else {}
        return int(r.get("clicks", 0)), int(r.get("impressions", 0)), r.get("position", 0)
    c, i, p = totals(start, end)
    pc, pi, _ = totals(pstart, pend)
    lines = [f"# Search Console — {start:%d %b} to {end:%d %b %Y}", "",
             f"- Clicks: **{c}** (previous week {pc}) · Impressions: **{i}** (previous week {pi}) · Average position: {p:.1f}" if i else
             f"- Clicks: {c} · Impressions: {i} (previous week {pi}). Little or no data yet: normal in the first weeks after the migration.", ""]
    lines += ["## Top queries", ""] + [f"- {r['keys'][0]} — {int(r['clicks'])} clicks, {int(r['impressions'])} impressions, position {r['position']:.1f}"
                                       for r in query(tok, start.isoformat(), end.isoformat(), ["query"])] or ["- No queries yet."]
    lines += ["", "## Top pages", ""] + [f"- {r['keys'][0]} — {int(r['clicks'])} clicks, {int(r['impressions'])} impressions"
                                         for r in query(tok, start.isoformat(), end.isoformat(), ["page"])] or ["- No pages yet."]
    try:
        sm = api(tok, "/sitemaps").get("sitemap", [])
        lines += ["", "## Sitemaps", ""] + [f"- {s['path']}: {'errors ' + str(s.get('errors')) if int(s.get('errors', 0)) else 'OK'}, last read {s.get('lastDownloaded', '—')[:10]}, "
                                            f"{sum(int(x.get('submitted', 0)) for x in s.get('contents', []))} URLs submitted" for s in sm]
    except Exception as e:
        lines += ["", f"Sitemaps: could not read ({e})"]
    try:
        counts = save_history(tok, start, end)
        lines += ["", "## History saved", "", "- " + ", ".join(f"{k}: {v} rows" for k, v in counts.items()) + f" → data/gsc/*/{start.isoformat()}.csv"]
    except Exception as e:  # noqa: BLE001
        lines += ["", f"History: could not save ({e})"]
    try:
        ins = inspect(tok, KEY_URLS)
        lines += ["", "## Key URLs in Google's index", ""] + [f"- {r[1]}: {r[3] or r[2]}" + (f" (last crawl {r[4]})" if r[4] else "") for r in ins]
    except Exception as e:  # noqa: BLE001
        lines += ["", f"URL inspection: could not run ({e})"]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        OUT.write_text(f"# Search Console\n\nError reading Search Console: {e}\n", encoding="utf-8")
        print("GSC error:", e)
        sys.exit(0)
