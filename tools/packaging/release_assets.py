#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check a reviewed release directory and optionally create a GitHub draft.

This is an integrity/metadata gate, not a firmware parser, hardware test or
license audit. Never stage proprietary backups or unreviewed binaries.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

REPO = "zentreq/occean"
SEMVER = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?")
SHA = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
NATIVE = {".fwsc", ".ufw", ".dfu", ".uf2", ".hex", ".bin"}
REQUIRED = (
    "device", "board_revisions", "package_format", "tested_updater",
    "build_provenance", "validation_status", "installation_notes",
    "recovery_notes", "unsupported_variants", "review_evidence",
    "license_notices", "source_commit",
)

def need(condition, message):
    if not condition:
        raise ValueError(message)

def regular(root, name):
    need(isinstance(name, str) and name not in ("", ".", "..")
         and re.fullmatch(r"[a-zA-Z0-9._-]+", name), "unsafe asset name")
    path = root / name
    need(path.is_file() and not path.is_symlink(), f"missing or nonregular: {name}")
    return path

def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) or (
        isinstance(value, list) and bool(value) and all(
            isinstance(x, str) and bool(x.strip()) for x in value))

def validate(root, version):
    need(SEMVER.fullmatch(version), "invalid version")
    manifest = json.loads(regular(root, "compatibility.json").read_text())
    need(manifest.get("version") == version, "version mismatch")
    entries = manifest.get("assets")
    need(isinstance(entries, list) and entries, "no reviewed firmware assets")
    files = {}
    prerelease = "-" in version
    source_commits = set()
    for entry in entries:
        name = entry["filename"]
        path = regular(root, name)
        personality = entry["personality"]
        device_slug = entry["device_slug"]
        revision = entry.get("board_revision_slug")
        need(SLUG.fullmatch(personality) and SLUG.fullmatch(device_slug)
             and (revision is None or SLUG.fullmatch(revision)), "bad asset slug")
        stem = "-".join(["occean", personality, device_slug] +
                        ([revision] if revision else []) + [version])
        need(path.stem == stem and path.suffix in NATIVE, f"invalid native filename: {name}")
        need(name not in files, f"duplicate firmware: {name}")
        for key in REQUIRED:
            need(nonempty(entry.get(key)), f"{name}: missing {key}")
        need(isinstance(entry["board_revisions"], list), "board revisions must be explicit list")
        need(COMMIT.fullmatch(entry["source_commit"]), "invalid public source commit")
        source_commits.add(entry["source_commit"])
        need(entry.get("public_review_approved") is True
             and entry.get("native_package_verified") is True
             and entry.get("recovery_reviewed") is True,
             f"{name}: review gates not approved")
        need(entry["validation_status"] in ("hardware-validated", "reviewed-experimental"),
             f"{name}: invalid validation status")
        if entry["validation_status"] == "reviewed-experimental":
            need(prerelease, "experimental assets require a prerelease version")
        need("raw" not in entry["package_format"].lower()
             and "dump" not in entry["package_format"].lower(), "raw backups not permitted")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        need(SHA.fullmatch(entry["sha256"]) and actual == entry["sha256"]
             and path.stat().st_size == entry["byte_length"] > 0, f"{name}: hash/length mismatch")
        files[name] = actual
        need(isinstance(entry["license_notices"], list), "license_notices must be list")
        for notice in entry["license_notices"]:
            need(re.fullmatch(r"(?:LICENSE|NOTICE)[a-zA-Z0-9._-]*\.txt", notice),
                 "license notice must be a named text asset")
            notice_path = regular(root, notice)
            need(notice_path.stat().st_size > 0, "empty license notice")
            files[notice] = hashlib.sha256(notice_path.read_bytes()).hexdigest()
    files["compatibility.json"] = hashlib.sha256(
        regular(root, "compatibility.json").read_bytes()).hexdigest()
    expected = "".join(f"{digest}  {name}\n" for name, digest in sorted(files.items()))
    checksum = regular(root, "SHA256SUMS.txt")
    need(checksum.read_text() == expected, "SHA256SUMS.txt does not match exact assets")
    files["SHA256SUMS.txt"] = hashlib.sha256(checksum.read_bytes()).hexdigest()
    return sorted(files), source_commits, prerelease

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("version")
    parser.add_argument("--create-draft", action="store_true")
    parser.add_argument("--target", help="40-character reviewed public release commit SHA")
    args = parser.parse_args()
    root = args.directory.resolve()
    try:
        assets, commits, prerelease = validate(root, args.version)
        print("Integrity and metadata checks passed:", ", ".join(assets))
        if args.create_draft:
            need(args.target and COMMIT.fullmatch(args.target), "--target must be reviewed commit SHA")
            for commit in sorted(commits | {args.target}):
                subprocess.run(["gh", "api", f"repos/{REPO}/commits/{commit}", "--jq", ".sha"],
                               check=True, stdout=subprocess.DEVNULL)
            tag = "v" + args.version
            cmd = ["gh", "release", "create", tag, "--repo", REPO,
                   "--draft", "--target", args.target, "--title", f"OCCEAN {tag}",
                   "--notes", "Draft: inspect compatibility.json, checksums, license notices and hardware evidence before publishing."]
            if prerelease:
                cmd.append("--prerelease")
            cmd.extend(str(root / name) for name in assets)
            subprocess.run(cmd, check=True)
            print("Draft created. Inspect uploaded bytes and complete manual review before publication.")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Release blocked: {error}\n")

if __name__ == "__main__":
    main()
