"""Build the .htaccess to upload during a release.

The repo's site/ontology/.htaccess states the *intended* latest version of
every module. During a release only one module is published, so another
module's intended version may not be on the server yet. Uploading the repo
file unchanged would then point that module's ontology IRI at a missing file.

This script keeps every line of the repo file, except that each 'latest'
redirect for a module other than the one being released is checked against
the files actually on the server:

  * intended version is on the server        -> keep it
  * otherwise, the server's current target   -> keep that (if it exists)
  * otherwise, the newest version on server  -> use that
  * otherwise                                -> comment the line out, so the
                                                IRI is not advertised yet

Usage (run by .github/workflows/publish-ontology.yml):
    python scripts/merge_htaccess.py --repo site/ontology/.htaccess \
        --server /tmp/server.htaccess --server-files /tmp/server-files.txt \
        --released core --out /tmp/upload.htaccess
"""

import argparse
import re
import sys

# Module IRI segment -> storage folder (and file stem) under rso/model/
FOLDERS = {
    "core": "rso-core",
    "architecture": "rso-arch-ext",
    "stpa": "rso-stpa-view",
}

LATEST = re.compile(
    r"^(?P<indent>\s*)RewriteRule\s+\^rso/(?P<mod>[a-z-]+)/\?\$\s+rso/(?P=mod)/(?P<ver>\S+)\s+\[R=303,L\]\s*$"
)


def latest_versions(text: str) -> dict[str, str]:
    out = {}
    for line in text.splitlines():
        m = LATEST.match(line)
        if m:
            out[m["mod"]] = m["ver"]
    return out


def on_server(module: str, version: str, files: set[str]) -> bool:
    folder = FOLDERS.get(module)
    if not folder:
        return False
    return f"rso/model/{folder}/{version}/{folder}.ttl" in files


def newest_on_server(module: str, files: set[str]) -> str | None:
    folder = FOLDERS.get(module)
    if not folder:
        return None
    pat = re.compile(rf"^rso/model/{re.escape(folder)}/(\d+)\.(\d+)\.(\d+)/{re.escape(folder)}\.ttl$")
    found = [tuple(int(x) for x in m.groups()) for f in files if (m := pat.match(f))]
    return ".".join(map(str, max(found))) if found else None


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True, help="repo .htaccess (intended state)")
    p.add_argument("--server", required=True, help="current server .htaccess (may be empty)")
    p.add_argument("--server-files", required=True, help="file list from 'lftp find rso/model'")
    p.add_argument("--released", required=True, help="module being released in this run")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    repo_text = open(a.repo, encoding="utf-8").read()
    try:
        server_latest = latest_versions(open(a.server, encoding="utf-8").read())
    except FileNotFoundError:
        server_latest = {}
    files = {
        line.strip().lstrip("./").rstrip("/")
        for line in open(a.server_files, encoding="utf-8")
        if line.strip()
    }

    out_lines = []
    for line in repo_text.splitlines():
        m = LATEST.match(line)
        if not m or m["mod"] == a.released:
            out_lines.append(line)
            continue
        mod, ver = m["mod"], m["ver"]
        if on_server(mod, ver, files):
            out_lines.append(line)
            print(f"{mod}: latest -> {ver} (published)")
            continue
        current = server_latest.get(mod)
        if not (current and on_server(mod, current, files)):
            current = newest_on_server(mod, files)
        if current:
            out_lines.append(line.replace(f"rso/{mod}/{ver}", f"rso/{mod}/{current}"))
            print(f"{mod}: {ver} not published yet; latest stays at published {current}")
        else:
            out_lines.append(f"{m['indent']}# pending first release of {mod} {ver}: " + line.strip())
            print(f"{mod}: {ver} not published yet and no live version; IRI not advertised yet")

    open(a.out, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
