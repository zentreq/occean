#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Create reviewed drafts, independently verify every upload, then publish."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.parse
import urllib.request

from fm1_native import verify
from release_assets import validate

ROOT = Path(__file__).resolve().parents[2]
REPO = 'zentreq/occean'


def gh(*args, binary=False):
    return subprocess.check_output(['gh', *args], text=not binary)


def find_release(tag, entry=None):
    # An unpublished draft may have a tag_name without an existing Git tag;
    # GET /releases/tags/{tag} then returns 404. The authenticated list includes it.
    page = 1
    while True:
        releases = json.loads(gh('api', f'repos/{REPO}/releases?per_page=100&page={page}'))
        matches = [r for r in releases if r['tag_name'] == tag]
        if not matches and entry:
            matches = [r for r in releases if r['draft'] and r['tag_name'].startswith('untagged-')
                       and r['name'] == entry['title']
                       and any(a['name'] == entry['filename'] and a.get('digest') == 'sha256:' + entry['sha256']
                               for a in r['assets'])]
        if len(matches) > 1:
            raise ValueError(f'ambiguous drafts: {tag}')
        if matches:
            return matches[0]
        if len(releases) < 100:
            return None
        page += 1


def refresh_draft_metadata(release, folder, names, entry, commit):
    if not release['draft']:
        return release
    notes = (ROOT / 'dist/notes' / f"{entry['version']}.md").read_text()
    gh('api', '--method', 'PATCH', f"repos/{REPO}/releases/{release['id']}",
       '-f', 'tag_name=v' + entry['version'], '-f', f'target_commitish={commit}',
       '-F', 'draft=true', '-F', 'prerelease=true', '-f', f"name={entry['title']}", '-f', f'body={notes}')
    for asset in release['assets']:
        if asset['name'] not in names:
            raise ValueError('unexpected pre-existing draft asset')
        expected = (folder / asset['name']).read_bytes()
        if asset.get('digest') == 'sha256:' + hashlib.sha256(expected).hexdigest():
            continue
        # A retry may have a newer public source commit in its generated metadata.
        # Never silently replace different firmware or third-party notices.
        if asset['name'] not in ('compatibility.json', 'SHA256SUMS.txt'):
            raise ValueError(f"different pre-existing draft asset: {asset['name']}")
        gh('api', '--method', 'DELETE', f"repos/{REPO}/releases/assets/{asset['id']}")
        url = release['upload_url'].split('{')[0] + '?name=' + urllib.parse.quote(asset['name'])
        request = urllib.request.Request(url, data=expected, method='POST', headers={
            'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
            'Accept': 'application/vnd.github+json', 'Content-Type': 'application/octet-stream'})
        with urllib.request.urlopen(request, timeout=60) as response:
            uploaded = json.load(response)
        if uploaded['name'] != asset['name']:
            raise ValueError('metadata replacement name mismatch')
    return json.loads(gh('api', f"repos/{REPO}/releases/{release['id']}"))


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
        release = find_release(tag, entry)
        if release is None:
            subprocess.run(['gh', 'release', 'create', tag, '--repo', REPO, '--draft', '--prerelease', '--target', commit,
                            '--title', entry['title'], '--notes-file', str(ROOT / 'dist/notes' / f"{entry['version']}.md"),
                            *[str(folder / n) for n in names]], check=True)
            release = find_release(tag, entry)
        if release is None:
            raise ValueError(f'draft not found after upload: {tag}')
        release = refresh_draft_metadata(release, folder, names, entry, commit)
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
        verified.append((tag, release['id'], release['draft']))
        print(f'Independently verified every uploaded asset: {tag}', flush=True)
    for tag, release_id, draft in verified:
        if draft:
            gh('api', '--method', 'PATCH', f'repos/{REPO}/releases/{release_id}',
               '-f', f'tag_name={tag}', '-F', 'draft=false', '-F', 'prerelease=true', '-f', 'make_latest=false')
        print(f'Published https://github.com/{REPO}/releases/tag/{tag}', flush=True)


if __name__ == '__main__':
    main()
