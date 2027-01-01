"""Check the release inventory, local links, figure references and paper metadata."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/EcstaticMurdockal/access-is-not-use"
SITE = "https://ecstaticmurdockal.github.io/access-is-not-use/"
MANIFEST = "MANIFEST_SHA256.json"


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def check_archive():
    files = json.loads(read(MANIFEST))
    if (ROOT / ".git").exists():
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        tracked = {p for p in tracked if p and p != MANIFEST and not p.startswith(".github/workflows/")}
        check(files.keys() == tracked, f"Inventory discrepancy {tracked ^ files.keys()}")
    for name, digest in files.items():
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, f"Changed {name}")
    print(f"Verified {len(files)} file digests")
    return files


def check_docs(files):
    external = set()
    count = 0
    for name in files:
        if name.endswith(".svg"):
            tree = ElementTree.parse(ROOT / name)
            ids = {node.get("id") for node in tree.iter() if node.get("id")}
            for node in tree.iter():
                ref = node.get("{http://www.w3.org/1999/xlink}href", node.get("href", ""))
                if ref.startswith("#"):
                    check(ref[1:] in ids, f"Missing SVG element in {name} {ref}")
        if not (name.endswith(".md") or name in ("docs/simulator.html", "docs/model.html", "CITATION.cff")):
            continue
        text = read(name)
        check("access-is-not-use-codes" not in text, f"Stale repository link in {name}")
        # Exclude code spans containing archival filenames and inactive URLs.
        prose = re.sub(r"`[^`]*`", "", text)
        pattern = r'\]\(([^)\s]+)|(?:href|src)=["\x27]([^"\x27]+)'
        refs = [a or b for a, b in re.findall(pattern, text)]
        visible = re.sub(pattern, "", prose)
        refs.extend(s.rstrip(".,") for s in re.findall(r'https?://[^\s<>"`]+', visible))
        for raw in refs:
            url = urlsplit(raw)
            if raw.startswith(SITE):
                target = url.path.removeprefix(urlsplit(SITE).path) or "simulator.html"
                check("docs/" + target in files, f"Unknown site target {raw}")
                if url.fragment:
                    check(f'id="{url.fragment}"' in read("docs/" + target), f"Missing section {raw}")
            if url.scheme or url.netloc:
                check(url.scheme in ("https", "http") and url.netloc, f"Invalid URL in {name}: {raw}")
                external.add(url.geturl())
                continue
            path = ((ROOT / name).parent / unquote(url.path)).resolve() if url.path else ROOT / name
            check(path.is_relative_to(ROOT) and path.exists(), f"Missing {raw} in {name}")
            if url.fragment and path.suffix == ".md":
                headings = re.findall(r"^#+ (.*)$", path.read_text(encoding="utf-8"), re.M)
                slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                check(unquote(url.fragment) in slugs, f"Missing anchor in {raw}")
            if url.fragment and path.suffix == ".html":
                check(f'id="{url.fragment}"' in path.read_text(encoding="utf-8"), f"Missing section {raw}")
            count += 1
    print(f"Verified {count} local links and parsed {len(external)} distinct external targets")
    return external


def check_paper():
    pdf = ROOT / "paper/access-is-not-use.pdf"
    source = read("paper/access-is-not-use.tex")
    info = subprocess.check_output(["pdfinfo", pdf], text=True)
    check(re.search(r"^Pages:\s+94\s*$", info, re.M), "Unexpected manuscript length")
    check(re.search(r"^Author:\s+Rhibull Tang\s*$", info, re.M), "Check manuscript author")
    for item in re.findall(r"\\(?:includegraphics(?:\[[^\]]*\])?|input)\{([^}]+)\}", source):
        check((ROOT / item).is_file(), f"Missing paper input {item}")
    links = subprocess.check_output(["pdfinfo", "-url", pdf], text=True).split()
    urls = {u for u in links if u.startswith(("http:", "https:"))}
    snapshot = f"{REPO}/tree/v1.5.0"
    expected = {snapshot, snapshot + "/replication/public_hearing_evidence"}
    edition = f"{REPO}/blob/v1.6.0/"
    note = edition + "docs/sources.md#"
    expected.update({
        note + "north-west-london-referrals", note + "north-west-london-transfers",
        note + "australian-maintenance-agreements",
        edition + "replication/london_queues/lewisham_june2007.pdf",
    })
    for url in expected:
        if url.startswith(edition):
            path, _, anchor = url.removeprefix(edition).partition("#")
            check((ROOT / path).is_file(), f"Missing cited file {path}")
            if anchor:
                check("## " + anchor.replace("-", " ") in read(path).lower(), f"Missing {anchor}")
    actual = {u for u in urls if u.startswith("https://github.com/EcstaticMurdockal/")}
    check(actual == expected and all(u in source.replace(r"\#", "#") for u in expected), "Unexpected paper archive links")
    print(f"Verified paper inputs, author and snapshot. Parsed {len(urls)} PDF URLs")
    return urls


def check_version():
    version = read("VERSION").strip()
    check(f"version: {version}\n" in read("CITATION.cff"), "CFF version mismatch")
    check(f'version = "{version}"' in read("pyproject.toml"), "Package version mismatch")
    check(f"## v{version}\n" in read("CHANGELOG.md"), "Missing release notes")
    check(SITE + "#compare" in read("README.md"), "Missing online equal-budget comparison")
    check(f"/releases/download/v{version}/simulator.html" in read("README.md"), "Check simulator URL")


if __name__ == "__main__":
    check_docs(check_archive())
    check_paper()
    check_version()
