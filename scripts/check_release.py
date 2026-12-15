"""Pre-publication checks for one RSO module release.

Run by .github/workflows/publish-ontology.yml, by scripts/test_release.sh,
or directly before tagging:

    pip install rdflib
    python scripts/check_release.py --file model/rso-core.ttl --module core \
        --version 0.2.1 --htaccess site/ontology/.htaccess

--module is the IRI segment: core, architecture or stpa.
Exits non-zero, listing every problem, if the release is not ready.
"""

import argparse
import re
import sys
import urllib.error
import urllib.request

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF

DEFAULT_BASE = "https://fitzgeraldsystems.com/ontology/rso"
VERSIONED = re.compile(r"/\d+\.\d+\.\d+$")
LATEST_LINE = re.compile(
    r"^\s*RewriteRule\s+\^rso/([a-z-]+)/\?\$\s+rso/\1/(\S+)\s+\[R=303,L\]", re.MULTILINE
)


def is_published(iri: str) -> bool:
    """True if the IRI resolves (following redirects) to a file on the site."""
    req = urllib.request.Request(iri, method="HEAD", headers={"Accept": "text/turtle"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError):
        return False


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--module", required=True, help="IRI segment: core, architecture or stpa")
    p.add_argument("--version", required=True)
    p.add_argument("--htaccess", required=True)
    p.add_argument("--base", default=DEFAULT_BASE)
    p.add_argument("--offline", action="store_true",
                   help="skip the checks that need the live website")
    a = p.parse_args()

    base = a.base.rstrip("/")
    errors: list[str] = []
    warnings: list[str] = []

    # 1. No leftover placeholder IRIs.
    text = open(a.file, encoding="utf-8").read()
    if "example.org" in text:
        errors.append("file still contains example.org IRIs")

    # 2. The file parses as Turtle.
    g = Graph()
    try:
        g.parse(a.file, format="turtle")
    except Exception as exc:  # rdflib raises several parser exception types
        print(f"FAIL: {a.file} is not valid Turtle: {exc}")
        return 1

    # 3. Ontology IRI, version IRI and version info match the release.
    onto = URIRef(f"{base}/{a.module}")
    if (onto, RDF.type, OWL.Ontology) not in g:
        found = ", ".join(str(s) for s in g.subjects(RDF.type, OWL.Ontology)) or "none"
        errors.append(f"owl:Ontology must be <{onto}> (found: {found})")
    else:
        version_iri = URIRef(f"{base}/{a.module}/{a.version}")
        if (onto, OWL.versionIRI, version_iri) not in g:
            found = ", ".join(str(o) for o in g.objects(onto, OWL.versionIRI)) or "none"
            errors.append(f"owl:versionIRI must be <{version_iri}> (found: {found})")

        infos = [str(o).split()[0] for o in g.objects(onto, OWL.versionInfo) if str(o).strip()]
        if a.version not in infos:
            errors.append(f'owl:versionInfo must start with "{a.version}" (found: {infos or "none"})')

        if not any(True for _ in g.objects(onto, URIRef("http://purl.org/dc/terms/license"))):
            warnings.append("no dcterms:license on the owl:Ontology header")

        # 4. RSO imports are pinned to a version and already published.
        for imp in g.objects(onto, OWL.imports):
            iri = str(imp)
            if not iri.startswith(base + "/"):
                continue  # BFO, CCO and other external imports are not checked here
            if not VERSIONED.search(iri):
                errors.append(f"import not pinned to a version: <{iri}> (use <{iri}/x.y.z>)")
            elif not a.offline and not is_published(iri):
                errors.append(f"imported version is not published yet: <{iri}>")

    # 5. .htaccess: this module's 'latest' line points to this version.
    #    Other modules' lines may name versions not released yet; the
    #    workflow (scripts/merge_htaccess.py) holds those back at upload time.
    ht = open(a.htaccess, encoding="utf-8").read()
    latest = {m.group(1): m.group(2) for m in LATEST_LINE.finditer(ht)}
    if a.module not in latest:
        errors.append(f"no active 'latest' RewriteRule for module '{a.module}' in {a.htaccess}")
    elif latest[a.module] != a.version:
        errors.append(
            f"{a.htaccess}: 'latest' line for {a.module} points to {latest[a.module]}, "
            f"expected {a.version}"
        )

    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        print(f"Release {a.module} {a.version} is NOT ready:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"Release {a.module} {a.version} passed all checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
