#!/usr/bin/env python3
"""Daily check that Claude really answers: the assistant (Worker ullswater-ai) and the ANTHROPIC_API_KEY of this repository.
Both fail silently: the assistant falls back to a smaller model and the www jobs stay green (23 Dec 2026 - 2 Jan 2027).
Exit code 0 = both fine, 1 = someone must act (reports/monitor_ia.md says what), 2 = could not be measured this time."""
import json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

ASK = os.environ.get("ASK_URL") or "https://api.ullswaterinvestments.com/ask"
CLAUDE = os.environ.get("CLAUDE_URL") or "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("ANTHROPIC_MODEL") or "claude-sonnet-5-5"  # same default as ayudas.py, ayudas_ia.py and i18n.py
UA = "Mozilla/5.0 (compatible; UllswaterMonitor/1.0; +https://www.ullswaterinvestments.com/)"
WAIT = float(os.environ.get("MONITOR_WAIT") or 30)
TRIES = 3
OK, BAD, UNKNOWN = 0, 1, 2


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": UA, **headers})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


def assistant():
    """One short question, as a visitor (path /monitor in the log). The answer says which engine wrote it."""
    st, body = post(ASK, {"q": "hola", "history": [], "stream": False, "page": {"host": "www.ullswaterinvestments.com", "path": "/monitor", "lang": "es", "site": "www"}},
                    {"Origin": "https://www.ullswaterinvestments.com"})
    if st == 429:
        return UNKNOWN, "Asistente: límite de preguntas alcanzado (429), sin comprobar."
    if st != 200:
        return BAD, f"**El asistente no contesta** (respuesta {st}). Revisa el Worker `ullswater-ai` en Cloudflare."
    try:
        engine = json.loads(body).get("engine")
    except ValueError:
        engine = None
    if engine == "claude":
        return OK, "Asistente: contesta Claude."
    return BAD, (f"**El asistente no contesta con Claude**, sino con «{engine}». Lo más probable es que la clave `ANTHROPIC_API_KEY` del Worker `ullswater-ai` "
                 "(Cloudflare) no valga o no tenga saldo. También pasa si se agota el tope diario de respuestas de Claude.")


def www_key():
    """The smallest possible request, with the model the www jobs use: finds a bad key, no credit and a retired model."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    where = "el secreto `ANTHROPIC_API_KEY` de GitHub (ullswater-www)"
    if not key:
        return BAD, f"**Falta {where}.** Sin él no se generan fichas de ayudas ni traducciones."
    st, body = post(CLAUDE, {"model": MODEL, "max_tokens": 1, "messages": [{"role": "user", "content": "hi"}]},
                    {"x-api-key": key, "anthropic-version": "2023-06-01"})
    if st == 200:
        return OK, "Web: la clave funciona."
    if st in (401, 403):
        return BAD, f"**La clave de la web no vale** (error {st}). Cambia {where}: mientras tanto no hay fichas de ayudas nuevas ni traducciones."
    if "credit balance" in body:
        return BAD, "**La cuenta de Anthropic de la web no tiene saldo.** Recárgala: mientras tanto no hay fichas de ayudas nuevas ni traducciones."
    if st in (400, 404):
        return BAD, f"**Anthropic rechaza las peticiones de la web** (error {st}, modelo `{MODEL}`). Puede que el modelo ya no exista."
    return UNKNOWN, f"Web: Anthropic no ha respondido bien ({st or 'sin conexión'}), sin comprobar."


def check(f):
    """A single bad answer can be a passing fault: only the last of TRIES counts."""
    for n in range(TRIES):
        status, text = f()
        if status == OK:
            break
        if n < TRIES - 1:
            time.sleep(WAIT)
    return status, text


def main():
    results = [check(assistant), check(www_key)]
    bad = [t for s, t in results if s == BAD]
    os.makedirs("reports", exist_ok=True)
    with open("reports/monitor_ia.md", "w", encoding="utf-8") as f:
        f.write(f"Comprobado el {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC.\n\n" + "".join(f"- {t}\n" for _, t in results)
                + ("\nEsta incidencia se cierra sola cuando las dos comprobaciones vuelvan a salir bien.\n" if bad else ""))
    print("\n".join(t for _, t in results))
    sys.exit(BAD if bad else UNKNOWN if any(s == UNKNOWN for s, _ in results) else OK)


if __name__ == "__main__":
    main()
