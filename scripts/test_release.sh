#!/usr/bin/env bash
# Local pre-release test for the RSO ontology modules.
#
# Usage (from the repository root):
#   scripts/test_release.sh                 test every module at the version in its file
#   scripts/test_release.sh core            test one module (core, architecture or stpa)
#   scripts/test_release.sh core 0.3.0      test one module against a specific version
#   scripts/test_release.sh --offline ...   skip the checks that need the live website
#
# Needs Python 3 with rdflib:  pip install rdflib
# Exit code 0 means every tested module is ready to tag and release.

set -uo pipefail
cd "$(dirname "$0")/.."

BASE="https://fitzgeraldsystems.com/ontology/rso"
HTACCESS="site/ontology/.htaccess"
OFFLINE=""
if [[ "${1:-}" == "--offline" ]]; then OFFLINE="--offline"; shift; fi

# Module IRI segment -> file in the repo
declare -A FILE=(
  [core]="model/rso-core.ttl"
  [architecture]="model/rso-arch-ext.ttl"
  [stpa]="model/rso-stpa-view.ttl"
)
EXAMPLES=(examples/*.ttl)

python3 -c "import rdflib" 2>/dev/null || { echo "rdflib is missing: pip install rdflib"; exit 2; }

# Read owl:versionInfo (first word) from a module file.
file_version() {
  python3 - "$1" "$BASE/$2" <<'PY'
import sys
from rdflib import Graph, URIRef
from rdflib.namespace import OWL
g = Graph(); g.parse(sys.argv[1], format="turtle")
infos = [str(o).split()[0] for o in g.objects(URIRef(sys.argv[2]), OWL.versionInfo) if str(o).strip()]
print(infos[0] if infos else "")
PY
}

if [[ $# -ge 1 ]]; then
  MODULES=("$1")
else
  MODULES=()
  for m in core architecture stpa; do [[ -f "${FILE[$m]}" ]] && MODULES+=("$m"); done
fi

failed=0
for m in "${MODULES[@]}"; do
  f="${FILE[$m]:-}"
  if [[ -z "$f" ]]; then echo "Unknown module '$m' (use core, architecture or stpa)"; exit 2; fi
  if [[ ! -f "$f" ]]; then echo "== $m: $f not found"; failed=1; continue; fi
  v="${2:-$(file_version "$f" "$m")}"
  echo "== $m $v ($f)"
  if [[ -z "$v" ]]; then
    echo "  - no owl:versionInfo found on <$BASE/$m>"; failed=1; continue
  fi
  python3 scripts/check_release.py --file "$f" --module "$m" --version "$v" \
    --htaccess "$HTACCESS" --base "$BASE" $OFFLINE || failed=1
  echo "   tag to release: ${m}-v${v}"
done

# Examples: must parse, should pin their RSO imports.
if [[ $# -eq 0 ]]; then
  for f in "${EXAMPLES[@]}"; do
    [[ -f "$f" ]] || continue
    echo "== example $f"
    python3 - "$f" "$BASE" <<'PY' || failed=1
import re, sys
from rdflib import Graph
from rdflib.namespace import OWL
g = Graph()
try:
    g.parse(sys.argv[1], format="turtle")
except Exception as exc:
    print(f"  - not valid Turtle: {exc}"); sys.exit(1)
if "example.org" in open(sys.argv[1], encoding="utf-8").read():
    print("  - still contains example.org IRIs"); sys.exit(1)
for imp in g.objects(None, OWL.imports):
    s = str(imp)
    if s.startswith(sys.argv[2] + "/") and not re.search(r"/\d+\.\d+\.\d+$", s):
        print(f"  warning: import not pinned to a version: <{s}>")
print("  parses OK")
PY
  done
fi

echo
if [[ $failed -eq 0 ]]; then echo "All checks passed."; else echo "Some checks FAILED (see above)."; fi
exit $failed
