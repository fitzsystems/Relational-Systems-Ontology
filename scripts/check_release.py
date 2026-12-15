"""Pre-publication checks for one RSO module release.

Run by .github/workflows/publish-ontology.yml, or locally before tagging:

    pip install rdflib
    python scripts/check_release.py --file model/rso-core.ttl --module core \
        --version 0.2.0 --htaccess site/ontology/.htaccess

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


def is_published(iri: str) -> bool:
    """True if the IRI resolves to a Turtle file on the site."""
    req = urllib.request.Request(iri, method="HEAD", headers={"Accept": "text/turtle"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError):
        return False


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--module", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--htaccess", required=True)
    p.add_argument("--base", default=DEFAULT_BASE)
    p.add_argument("--offline", action="store_true", help="skip checking that imports are published")
    a = p.parse_args()

    base = a.base.rstrip("/")
    errors: list[str] = []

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

    # 3. Ontology IRI, version IRI and version info match the tag.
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

        # 4. RSO imports are pinned to a version and already published.
        for imp in g.objects(onto, OWL.imports):
            iri = str(imp)
            if not iri.startswith(base + "/"):
                continue  # BFO, CCO and other external imports are not checked here
            if not VERSIONED.search(iri):
                errors.append(f"import not pinned to a version: <{iri}> (use .../<module>/<x.y.z>)")
            elif not a.offline and not is_published(iri):
                errors.append(f"imported version is not published yet: <{iri}>")

    # 5. The .htaccess 'latest' redirect for this module points to this version.
    ht = open(a.htaccess, encoding="utf-8").read()
    m = re.search(
        rf"^\s*RewriteRule\s+\^rso/{re.escape(a.module)}/\?\$\s+rso/{re.escape(a.module)}/(\S+)\s+\[R=303,L\]",
        ht,
        re.MULTILINE,
    )
    if not m:
        errors.append(f"no active 'latest' RewriteRule for module '{a.module}' in {a.htaccess}")
    elif m.group(1) != a.version:
        errors.append(
            f"{a.htaccess}: 'latest' line for {a.module} points to {m.group(1)}, expected {a.version}"
        )

    if errors:
        print(f"Release {a.module} {a.version} is NOT ready:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"Release {a.module} {a.version} passed all checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
