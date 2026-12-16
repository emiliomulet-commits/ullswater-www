"""Content-Security-Policy for www, calls and tenders (audit item 81). The policy lives in security/csp.json.

  python scripts/csp.py print                       the header value, one line
  python scripts/csp.py check site [site-tenders]   scan built HTML for scripts, styles, fonts, frames and forms the policy would block
  python scripts/csp.py cloudflare                  show the zone's content security rules next to security/csp.json (read only)
  python scripts/csp.py cloudflare --apply --action log|allow
                                                    copy security/csp.json into the rule; "allow" enforces it, "log" only reports

The cloudflare command needs CLOUDFLARE_ZONE_ID and CLOUDFLARE_API_TOKEN (permission "Page Shield" or "Zone Settings Write"),
and takes --rule <id> when the zone has more than one content security rule. --apply is the only call that changes production;
the way back is the same command with the previous value (printed before every change) or --action log.
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
POLICY = json.loads((ROOT / "security" / "csp.json").read_text(encoding="utf-8"))
API = "https://api.cloudflare.com/client/v4"


def header(policy=POLICY):
    return "; ".join(f"{k} {' '.join(v)}" for k, v in policy["directives"].items())


def parse_header(value):
    out = {}
    for part in (value or "").split(";"):
        bits = part.split()
        if bits:
            out[bits[0]] = bits[1:]
    return out


# ---------- check: static scan of built pages ----------
FALLBACK = {"script-src", "style-src", "font-src", "img-src", "connect-src", "frame-src", "object-src"}


def allowed(directive, url, page_origin):
    d = POLICY["directives"]
    sources = d.get(directive, d.get("default-src", []) if directive in FALLBACK else None)
    if sources is None:
        return True
    p = urlsplit(url)
    if p.scheme in ("data", "blob"):
        return f"{p.scheme}:" in sources
    origin = f"{p.scheme}://{p.netloc}"
    if origin == page_origin:
        return "'self'" in sources
    for s in sources:
        if s == f"{p.scheme}:" or s == origin or url.startswith(s.rstrip("/") + "/"):
            return True
        if s.startswith("https://*.") and p.scheme == "https" and p.netloc.endswith(s[9:]):
            return True
    return False


class Refs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []  # (directive, url)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("src"):
            self.refs.append(("script-src", a["src"]))
        elif tag == "link" and a.get("href"):
            rel = (a.get("rel") or "").lower()
            if "stylesheet" in rel:
                self.refs.append(("style-src", a["href"]))
            elif "preload" in rel:
                kind = {"font": "font-src", "style": "style-src", "script": "script-src", "image": "img-src"}.get(a.get("as", ""))
                if kind:
                    self.refs.append((kind, a["href"]))
        elif tag in ("iframe", "frame") and a.get("src"):
            self.refs.append(("frame-src", a["src"]))
        elif tag == "img" and a.get("src"):
            self.refs.append(("img-src", a["src"]))
        elif tag in ("object", "embed") and (a.get("data") or a.get("src")):
            self.refs.append(("object-src", a.get("data") or a.get("src")))
        elif tag == "form":
            self.refs.append(("form-action", a.get("action") or ""))


CSS_URL = re.compile(r"""(@import\s+(?:url\()?|url\()\s*['"]?([^'")\s]+)""")


def check(dirs, host_of):
    problems = {}
    pages = 0
    for d in dirs:
        d = Path(d)
        origin = f"https://{host_of.get(d.name, POLICY['hosts'][1])}"
        for f in d.rglob("*.html"):
            pages += 1
            text = f.read_text(encoding="utf-8", errors="replace")
            p = Refs()
            try:
                p.feed(text)
            except Exception:
                continue
            refs = list(p.refs)
            for m in CSS_URL.finditer(text):  # inline <style>: @import and url() (fonts mostly)
                refs.append(("style-src" if m.group(1).startswith("@import") else "font-src", m.group(2)))
            for directive, url in refs:
                if not url.startswith(("http://", "https://", "//", "data:", "blob:")):
                    continue  # relative: same origin
                if url.startswith("//"):
                    url = "https:" + url
                if directive == "font-src" and (url.startswith("data:image/") or
                                                urlsplit(url).path.rsplit(".", 1)[-1] in ("png", "jpg", "jpeg", "svg", "webp", "gif")):
                    directive = "img-src"
                if not allowed(directive, url, origin):
                    key = (directive, f"{urlsplit(url).scheme}://{urlsplit(url).netloc}")
                    problems.setdefault(key, []).append(str(f.relative_to(d)))
    print(f"{pages} pages checked against security/csp.json")
    for (directive, origin), files in sorted(problems.items()):
        print(f"  BLOCKED {directive} {origin}: {len(files)} pages, e.g. {files[0]}")
    return 1 if problems else 0


# ---------- cloudflare: content security rule (client-side security, formerly Page Shield) ----------
def cf(method, path, body=None):
    token = os.environ.get("CLOUDFLARE_API_TOKEN")
    zone = os.environ.get("CLOUDFLARE_ZONE_ID")
    if not token or not zone:
        sys.exit("Set CLOUDFLARE_API_TOKEN and CLOUDFLARE_ZONE_ID.")
    req = urllib.request.Request(f"{API}/zones/{zone}/page_shield{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    if not data.get("success"):
        sys.exit(f"Cloudflare error: {data.get('errors')}")
    return data["result"]


def diff(current, wanted):
    a, b = parse_header(current), parse_header(wanted)
    lines = []
    for k in sorted(set(a) | set(b)):
        add = [x for x in b.get(k, []) if x not in a.get(k, [])]
        rem = [x for x in a.get(k, []) if x not in b.get(k, [])]
        if k not in a:
            lines.append(f"  + {k} {' '.join(b[k])}")
        elif k not in b:
            lines.append(f"  - {k} {' '.join(a[k])}")
        elif add or rem:
            lines.append(f"  ~ {k}: " + " ".join([f"+{x}" for x in add] + [f"-{x}" for x in rem]))
    return lines or ["  (same directives)"]


def cloudflare(args):
    rules = cf("GET", "/policies")
    for r in rules:
        print(f"rule {r['id']}  action={r['action']}  enabled={r['enabled']}  expression={r['expression']}")
        print(f"  description: {r.get('description', '')}")
    if args.rule:
        rules = [r for r in rules if r["id"] == args.rule]
    if len(rules) != 1:
        sys.exit("Expected exactly one content security rule; pass --rule <id>." if rules else "No content security rule found.")
    rule = rules[0]
    wanted = header()
    print("\nChanges from the rule to security/csp.json:")
    print("\n".join(diff(rule["value"], wanted)))
    action = args.action or rule["action"]
    if action != rule["action"]:
        print(f"  action: {rule['action']} -> {action}")
    if not args.apply:
        print("\nRead only. Add --apply to write it.")
        return 0
    print(f"\nPrevious value (to undo):\n{rule['value']}\n")
    body = {"action": action, "expression": rule["expression"], "enabled": True, "value": wanted,
            "description": rule.get("description") or "CSP www, calls, tenders (security/csp.json)"}
    new = cf("PUT", f"/policies/{rule['id']}", body)
    print(f"Updated rule {new['id']}: action={new['action']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("print")
    c = sub.add_parser("check")
    c.add_argument("dirs", nargs="+")
    c.add_argument("--host", action="append", default=[], help="dirname=host, e.g. site-tenders=tenders.ullswaterinvestments.com")
    c.add_argument("--warn-only", action="store_true")
    f = sub.add_parser("cloudflare")
    f.add_argument("--rule")
    f.add_argument("--apply", action="store_true")
    f.add_argument("--action", choices=["log", "allow"])
    args = ap.parse_args()
    if args.cmd == "print":
        print(header())
        return 0
    if args.cmd == "check":
        hosts = dict(h.split("=", 1) for h in args.host)
        rc = check(args.dirs, hosts)
        return 0 if args.warn_only else rc
    return cloudflare(args)


if __name__ == "__main__":
    sys.exit(main())
