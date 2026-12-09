#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Rebuild reviewed FM-1 packages and require exact archival hashes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from fm1_native import verify
from release_assets import validate

ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT / 'releases/fm1-import/catalog.json').read_text())
IMPORT = ROOT / 'third_party/fm1-import'
SIZES = re.compile(r'image (\d+) B; RAM \.data\+\.bss (\d+) B of (\d+); pool (\d+) B of (\d+); RAM code (\d+) B of (\d+)')


def stage(entry, package, output, source_commit, build_evidence):
    report = verify(package, entry['package_identity'], entry['loader_sha256'])
    if report['sha256'] != entry['sha256'] or report['byte_length'] != entry['byte_length']:
        raise ValueError(f"Rebuild differs from recovered exact file: {entry['version']}")
    folder = output / entry['version']
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(package, folder / entry['filename'])
    metadata = dict(CATALOG['common'])
    metadata.update({k: entry[k] for k in ('filename', 'sha256', 'byte_length', 'review_evidence')})
    metadata.update({'source_commit': source_commit,
        'build_provenance': f"OCCEAN public source {source_commit}; public base {entry['upstream_repository']}@{entry['upstream_commit']}; overlays {entry['patches']}; JieLi jieli-linux-toolchains-20260730.1 SHA256 a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd; packaging SDK d179b4484759423312073f5fbb232501aa491047; BT SDK 64afb30b805af5f5d3c2e6471e970c3fd0ba40ad; unchanged upstream guards; exact recovered firmware SHA256 reproduced.",
        'embedded_release': entry['embedded_release'], 'original_filename': entry['original_filename'],
        'package_identity': entry['package_identity'], 'known_limitations': entry['known_limitations'],
        'native_verification': report, 'build_measurements': build_evidence,
        'source_recipe': {'repository': entry['upstream_repository'], 'commit': entry['upstream_commit'], 'patches': entry['patches']}})
    for notice in metadata['license_notices']:
        shutil.copyfile(IMPORT / notice, folder / notice)
    manifest = {'version': entry['version'], 'assets': [metadata]}
    (folder / 'compatibility.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    names = [entry['filename'], *metadata['license_notices'], 'compatibility.json']
    (folder / 'SHA256SUMS.txt').write_text(''.join(f"{hashlib.sha256((folder / n).read_bytes()).hexdigest()}  {n}\n" for n in sorted(names)))
    validate(folder, entry['version'])
    notes = output / 'notes'
    notes.mkdir(exist_ok=True)
    (notes / f"{entry['version']}.md").write_text(
        f"# {entry['title']}\n\nExperimental archive pre-release for the original M-VAVE FM-1 only. The native firmware bytes are identical to the reviewed file; the OCCEAN filename is a distribution alias.\n\n"
        f"**Original embedded release:** `{entry['embedded_release']}`. **Original product identity:** `{entry['package_identity']}`.\n\n"
        f"**SHA-256:** `{entry['sha256']}` ({entry['byte_length']} bytes).\n\n"
        f"{entry['review_evidence']}\n\n{entry['known_limitations']}\n\n"
        f"Free application RAM: {build_evidence['application_ram_free']} B. Free pool: {build_evidence['pool_free']} B. Original memory limits remain enforced.\n\n"
        f"{metadata['installation_notes']}\n\n{metadata['recovery_notes']}\n\n"
        f"Unsupported: {metadata['unsupported_variants']}\n\n"
        f"Download the individual `.fwsc`, `SHA256SUMS.txt`, `compatibility.json` and license notices below. GitHub's automatic source archives are not firmware. Corresponding source is the public base plus the exact overlays and build recipe in [this release commit](https://github.com/zentreq/occean/tree/{source_commit}/third_party/fm1-import).\n")
    print(f"Verified and staged {entry['filename']}: {report['sha256']}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('family', choices=('dual6', '143', '144'))
    p.add_argument('--source', type=Path, default=ROOT / 'work/source')
    p.add_argument('--output', type=Path, default=ROOT / 'dist')
    a = p.parse_args()
    source = a.source.resolve()
    source_commit = os.environ.get('GITHUB_SHA') or subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    entries = [e for e in CATALOG['assets'] if e['family'] == a.family]
    pin = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip()
    if not entries or any(e['upstream_commit'] != pin for e in entries):
        raise ValueError('source pin mismatch')
    logs = ROOT / 'build-evidence'
    logs.mkdir(exist_ok=True)
    for entry in entries:
        # This is an isolated CI checkout owned by this build; no user edits exist here.
        subprocess.run(['git', 'restore', '--source=HEAD', '--staged', '--worktree', '.'], cwd=source, check=True)
        for patch in entry['patches']:
            path = IMPORT / 'patches' / patch
            subprocess.run(['git', 'apply', '--check', str(path)], cwd=source, check=True)
            subprocess.run(['git', 'apply', str(path)], cwd=source, check=True)
        subprocess.run(['git', 'diff', '--check'], cwd=source, check=True)
        cmd = ['python3', 'tools/build.py', '--ble', '--release', entry['embedded_release']]
        r = subprocess.run(cmd, cwd=source, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (logs / f"{entry['version']}.log").write_text(r.stdout)
        print(r.stdout, flush=True)
        if r.returncode:
            raise RuntimeError(f"Upstream guarded build failed: {entry['version']}")
        matches = SIZES.findall(r.stdout)
        if len(matches) != 1 or '  FAIL ' in r.stdout or 'measure: no package' in r.stdout:
            raise ValueError('missing successful guarded target measurement')
        image, ram, ram_total, pool, pool_total, code, code_total = map(int, matches[0])
        evidence = {'image_bytes': image, 'application_ram_free': ram_total-ram, 'pool_free': pool_total-pool, 'ram_code_used': code}
        if evidence['application_ram_free'] != entry['application_ram_free'] or evidence['pool_free'] != entry['pool_free']:
            raise ValueError('target memory does not reproduce reviewed measurement')
        stage(entry, source / 'build' / f"playloop-bt-{entry['embedded_release']}.fwsc", a.output, source_commit, evidence)


if __name__ == '__main__':
    main()
