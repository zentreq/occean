# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OCCEAN contributors
"""Conservative repository hygiene check; not a secrets or license audit."""
from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "README.md", "LICENSE.md", "CONTRIBUTING.md", "SECURITY.md",
    "CODE_OF_CONDUCT.md", "docs/release-policy.md",
    "LICENSES/MIT.txt", "LICENSES/MPL-2.0.txt",
    "LICENSES/CC-BY-4.0.txt", "LICENSES/CC-BY-SA-4.0.txt",
    "LICENSES/CERN-OHL-P-2.0.txt",
}
BLOCKED_TOP = {"local", "backups", "vendor-firmware"}
BLOCKED_SUFFIX = {".fwsc", ".ufw", ".syx", ".dmg", ".zip", ".bin", ".elf", ".hex", ".uf2", ".pem", ".key"}
MAX_BYTES = 2 * 1024 * 1024

def main():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    paths = {p.decode("utf-8") for p in raw.split(b"\0") if p}
    errors = [f"Missing required file: {p}" for p in sorted(REQUIRED - paths)]
    for name in sorted(paths):
        path = PurePosixPath(name)
        if (path.parts[0] in BLOCKED_TOP or name.startswith("captures/private/")
                or path.suffix.lower() in BLOCKED_SUFFIX
                or (path.name.startswith(".env") and path.name != ".env.example")):
            errors.append(f"Review prohibited tracked path: {name}")
            continue
        file = ROOT / name
        if file.is_symlink() or not file.is_file():
            errors.append(f"Review non-regular file: {name}")
            continue
        if file.stat().st_size > MAX_BYTES:
            errors.append(f"Review large tracked file: {name}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Repository hygiene: {len(paths)} tracked files checked.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
