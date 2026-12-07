"""Non-destructive checks for frozen blobs, repository links and packaging exclusions."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))')
REFERENCE = re.compile(r'^\s*\[[^]\n]+\]:\s*(?:<([^>\n]+)>|([^\s)\n]+))', re.M)
TOKEN = re.compile(rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----|"
                   rb"\b(?:ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{65,}|AKIA[A-Z0-9]{16})\b")
SENSITIVE_NAME = re.compile(r"(^|/)(?:\.env(?:\..*)?|id_rsa|id_ed25519|credentials(?:\.json)?|"
                            r"data/raw|hedge[12]_(?:flanker|stroop)\.csv|"
                            r"btsrw_standard_.+\.csv|dmcc_stroop\.csv|(?:stroop|simon|ant_flanker)\.csv)(?:$|/)")

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tracked(root: Path) -> list[str]:
    return [p for p in subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0") if p]


def links(text: str):
    """Yield explicit Markdown links, skipping fenced examples."""
    hidden = re.sub(r"(?ms)^ *(\x60{3}|~{3})[^\n]*\n.*?^ *\1[^\n]*", "", text)
    for pat in (LINK, REFERENCE):
        for a, b in pat.findall(hidden):
            yield a or b


def check(root: Path) -> dict:
    paths = tracked(root)
    filelist = set(paths)
    baseline = json.loads((root / "release-integrity.json").read_text(encoding="utf-8"))
    errors, external = [], set()
    duplicates = collections.defaultdict(list)
    allowed = set(baseline["sha256"]) | {"release-integrity.json"}
    if filelist != allowed:
        errors.append("Tracked files differ from release allowlist")
    for rel, digest in baseline["sha256"].items():
        p = root / rel
        if not p.is_file() or sha(p) != digest:
            errors.append(f"Release bytes changed: {rel}")
    for name in paths:
        p = root / name
        if p.is_symlink() or SENSITIVE_NAME.search(name) or p.suffix.lower() in {".mat", ".xlsx", ".docx", ".pdf", ".zip"}:
            errors.append(f"Unexpected data/credential/symlink path: {name}")
        raw = p.read_bytes()
        if TOKEN.search(raw):
            errors.append(f"Secret-like token pattern: {name}")
        duplicates[hashlib.sha256(raw).hexdigest()].append(name)
        if p.suffix.lower() != ".md":
            continue
        for url in links(raw.decode("utf-8")):
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                external.add(url)
                continue
            if not parsed.path:
                continue
            dest = (p.parent / unquote(parsed.path)).resolve()
            if not dest.is_relative_to(root):
                errors.append(f"Link leaves repository: {name} -> {url}")
            elif not dest.exists():
                errors.append(f"Missing link target: {name} -> {url}")
            elif dest.is_file() and dest.relative_to(root).as_posix() not in filelist:
                errors.append(f"Link target not tracked: {name} -> {url}")
    markdown = [name for name in paths if name.endswith(".md")]
    return {"release_integrity_files": len(baseline["sha256"]), "tracked_files": len(paths), "explicit_markdown_files": len(markdown),
            "external_references_extracted_not_reachability_checked": len(external),
            "byte_identical_duplicates": [names for names in duplicates.values() if len(names) > 1],
            "validation_scope": "explicit paths, tracked files, high-confidence token patterns; no historical secret guarantee",
            "errors": errors}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT)
    a = p.parse_args()
    report = check(a.root.resolve())
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
