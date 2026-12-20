# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OCCEAN contributors
"""Conservative repository hygiene check; not a secrets or license audit."""
import argparse
from pathlib import Path, PurePosixPath
from posixpath import normpath
import re
from urllib.parse import unquote, urlsplit
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "README.md", "AGENTS.md", "docs/standard.md", "LICENSE.md", "CONTRIBUTING.md", "SECURITY.md",
    "CODE_OF_CONDUCT.md", "docs/release-policy.md",
    "LICENSES/MIT.txt", "LICENSES/MPL-2.0.txt",
    "LICENSES/CC-BY-4.0.txt", "LICENSES/CC-BY-SA-4.0.txt",
    "LICENSES/CERN-OHL-P-2.0.txt",
}
BLOCKED_DIRS = {"local", "backups", "vendor-firmware"}
BLOCKED_SUFFIX = {".fwsc", ".ufw", ".syx", ".dmg", ".zip", ".bin", ".elf", ".hex", ".uf2", ".pem", ".key",
                  ".p12", ".pfx", ".dsym", ".map", ".dmp"}
MAX_BYTES = 2 * 1024 * 1024


def review_text(name, text, paths, *, public=True):
    """Check inline local Markdown links and direct action references offline."""
    if name.endswith(".md"):
        prose = re.sub(r"^\x60\x60\x60.*?^\x60\x60\x60.*?$", "", text, flags=re.M | re.S)
        for link in re.findall(r"\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)", prose):
            url = urlsplit(link.strip("<>"))
            if url.scheme or url.netloc or not url.path:
                continue
            target = unquote(url.path)
            base = PurePosixPath(name).parent
            dest = normpath(target.lstrip("/") if target.startswith("/") else str(base / target))
            if dest != "." and dest not in paths and not any(p.startswith(dest + "/") for p in paths):
                yield f"Broken relative link in {name}: {dest}"
        if name == "AGENTS.md":
            links = ("docs/standard.md",) if public else (
                "https://github.com/zentreq/occean#principles",
                "https://github.com/zentreq/occean/blob/main/docs/standard.md",
            )
            if not any(f"]({link})" in prose for link in links):
                yield "AGENTS.md must link to the ZenTreq standard"
    if name.startswith(".github/workflows/"):
        for ref in re.findall(r"^\s*(?:-\s+)?uses:\s*([^\s#]+)", text, re.M):
            ref = ref.strip("\"'")
            if not ref.startswith("./") and not re.fullmatch(r".+@[0-9a-f]{40}", ref):
                yield f"Unpinned action in {name}"
    if re.search(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{36,}", text):
        yield f"Review possible credential in {name}"


def review(root, *, public):
    """Apply the common rules everywhere and the publication policy in OCCEAN."""
    root = root.resolve()
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    paths = {p.decode("utf-8") for p in raw.split(b"\0") if p}
    required = REQUIRED if public else {"README.md", "AGENTS.md"}
    errors = [f"Missing required file: {p}" for p in sorted(required - paths)]
    for name in sorted(paths):
        path = PurePosixPath(name)
        if not public:
            if path.name == ".env" or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}:
                errors.append(f"Review possible credential path: {name}")
            if not name.endswith(".md") and not name.startswith(".github/workflows/"):
                continue
        if path.name == ".gitkeep":
            errors.append(f"Create the directory with its first implementation: {name}")
            continue
        if (any(part.lower() in BLOCKED_DIRS or part.lower().endswith(".dsym") for part in path.parts) or name.startswith("captures/private/")
                or path.suffix.lower() in BLOCKED_SUFFIX
                or (path.name.startswith(".env") and path.name != ".env.example")):
            errors.append(f"Review prohibited tracked path: {name}")
            continue
        file = root / name
        if file.resolve() != file or not file.is_file():
            errors.append(f"Review non-regular file: {name}")
            continue
        if file.stat().st_size > MAX_BYTES:
            errors.append(f"Review large tracked file: {name}")
            continue
        data = file.read_bytes()
        if b"\0" not in data:
            errors.extend(review_text(name, data.decode("utf-8", errors="replace"), paths, public=public))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="check a separate ZenTreq checkout offline")
    args = parser.parse_args()
    root = args.project or ROOT
    errors = review(root, public=root.resolve() == ROOT)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Repository checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
