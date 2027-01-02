"""Daily refresh of the Italian incentives snapshot from a computer in Spain or Italy.

incentivitalia.gov.it / incentivi.gov.it do not answer to GitHub's servers (every address times out, checked 2 Jan 2027), so the builds cannot
renew content/agevolazioni_it_cache.json by themselves. This script does it from a normal computer: it updates its own copy of the repo,
downloads the official open-data file, and pushes only the snapshot to main. The commit is [skip ci]: the next scheduled build publishes it.

    python scripts/refrescar_italia.py            download, commit and push (does nothing if today's snapshot is already there)
    python scripts/refrescar_italia.py --prueba   download and show the numbers, without leaving any change

Run it in a clone used only for this: local changes in it are discarded. On Windows it is started by the task «Ullswater - ayudas Italia»
(scripts/instalar_tarea_italia.ps1).
"""
import subprocess
import sys
from datetime import date

import agevolazioni_it as ag

FILE = "content/agevolazioni_it_cache.json"


def git(*args):
    r = subprocess.run(["git", "-C", str(ag.ROOT), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"git {args[0]}: {r.stderr.strip()}")
    return r.stdout.strip()


def sync():
    git("fetch", "--quiet", "--depth", "1", "origin", "main")
    git("reset", "--quiet", "--hard", "FETCH_HEAD")


def main(prueba=False):
    if prueba:
        before = ag.CACHE.read_bytes()
        try:
            ag.refresh()
            print("test only:", ag.summary())
        finally:
            ag.CACHE.write_bytes(before)
        return
    if git("rev-parse", "--abbrev-ref", "HEAD") != "main" or not (ag.ROOT / ".solo-refresco-italia").exists():
        raise RuntimeError("run it only in the clone made by instalar_tarea_italia.ps1: this script discards local changes")
    for attempt in range(3):  # another commit can reach main while we download
        sync()
        if ag.load_cache().get("updated") == date.today().isoformat():
            print("already refreshed today")
            return
        ag.refresh()
        git("add", FILE)
        git("-c", "user.name=ullswater-bot", "-c", "user.email=actions@users.noreply.github.com",
            "commit", "--quiet", "-m", "Refresh Italian incentives snapshot [skip ci]")
        try:
            git("push", "--quiet", "origin", "HEAD:main")
            print("snapshot pushed:", ag.summary())
            return
        except RuntimeError as e:
            print(f"push attempt {attempt + 1} failed: {e}")
    raise RuntimeError("the snapshot could not be pushed")


if __name__ == "__main__":
    main("--prueba" in sys.argv[1:])
