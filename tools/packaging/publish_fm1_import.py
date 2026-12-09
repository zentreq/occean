#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Create reviewed drafts, independently verify every upload, then publish."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from fm1_native import verify
from release_assets import validate

ROOT = Path(__file__).resolve().parents[2]
REPO = 'zentreq/occean'


def gh(*args, binary=False):
    return subprocess.check_output(['gh', *args], text=not binary)


def main():
    catalog = json.loads((ROOT / 'releases/fm1-import/catalog.json').read_text())
    commit = os.environ['GITHUB_SHA']
    if gh('api', f'repos/{REPO}/commits/{commit}', '--jq', '.sha').strip() != commit:
        raise ValueError('public source commit is unavailable')
    plans = []
    for entry in catalog['assets']:
        folder = ROOT / 'dist' / entry['version']
        names, source_commits, prerelease = validate(folder, entry['version'])
        manifest = json.loads((folder / 'compatibility.json').read_text())
        if source_commits != {commit} or not prerelease:
            raise ValueError('source/prerelease gate')
        verify(folder / entry['filename'], entry['package_identity'], entry['loader_sha256'])
        plans.append((entry, folder, names))
    # Validate all packages before making any release visible.
    verified = []
    for entry, folder, names in plans:
        tag = 'v' + entry['version']
        existing = subprocess.run(['gh', 'release', 'view', tag, '--repo', REPO, '--json', 'id,isDraft,isPrerelease'], capture_output=True, text=True)
        if existing.returncode:
            subprocess.run(['gh', 'release', 'create', tag, '--repo', REPO, '--draft', '--prerelease', '--target', commit,
                            '--title', entry['title'], '--notes-file', str(ROOT / 'dist/notes' / f"{entry['version']}.md"),
                            *[str(folder / n) for n in names]], check=True)
        release = json.loads(gh('api', f'repos/{REPO}/releases/tags/{tag}'))
        if not release['prerelease']:
            raise ValueError(f'existing release is not experimental: {tag}')
        if {a['name'] for a in release['assets']} != set(names):
            raise ValueError(f'uploaded asset inventory differs: {tag}')
        with tempfile.TemporaryDirectory() as tmp:
            for asset in release['assets']:
                # Fetch the server's uploaded bytes via a fresh HTTP request.
                data = gh('api', f"repos/{REPO}/releases/assets/{asset['id']}", '-H', 'Accept: application/octet-stream', binary=True)
                expected = (folder / asset['name']).read_bytes()
                if data != expected or hashlib.sha256(data).hexdigest() != hashlib.sha256(expected).hexdigest():
                    raise ValueError(f"uploaded bytes differ: {tag}/{asset['name']}")
                (Path(tmp) / asset['name']).write_bytes(data)
            validate(Path(tmp), entry['version'])
            verify(Path(tmp) / entry['filename'], entry['package_identity'], entry['loader_sha256'])
        verified.append((tag, release['draft']))
        print(f'Independently verified every uploaded asset: {tag}', flush=True)
    for tag, draft in verified:
        if draft:
            subprocess.run(['gh', 'release', 'edit', tag, '--repo', REPO, '--draft=false', '--prerelease', '--latest=false'], check=True)
        print(f'Published https://github.com/{REPO}/releases/tag/{tag}', flush=True)


if __name__ == '__main__':
    main()
