# Firmware release downloads

OCCEAN publishes individually downloadable, native device update packages as GitHub Release assets. A ZIP bundle is optional and must never be the sole firmware download. GitHub's automatic source archives are separate from firmware assets.

## Naming and metadata

Use `occean-<personality>-<device>[-<board-revision>]-<version>.<native-extension>`, with lowercase stable slugs and semantic versions. Use .fwsc where required by a verified M-VAVE update path; retain other native extensions where appropriate. Example (illustrative, not a released file): `occean-grain-galaxia-0.1.0.fwsc`. Do not rename raw application .bin or .elf to .fwsc.

Each release includes SHA256SUMS.txt and compatibility.json with per-asset filename, SHA-256, byte length, device/model, board revisions, package format, tested updater, source commit, build/toolchain provenance, validation status and installation/recovery notes. Document unsupported variants and known limitations. Include applicable license notices.

## Archive workflows

For the reviewed FM-1 collection, pull requests build and check packages without publishing. For the USB1 prerelease, use the separate PlayLoop workflow. After review, a maintainer can run either publication workflow manually on `main`. Review the exact revision and existing release assets before dispatch.

## Release gate

- Build the device-specific native update package from reviewed source and legally distributable dependencies.
- Verify format, checksums, identity, flash layout and package contents; independently verify the exact downloadable file.
- Establish target compatibility and a recovery path; document actual hardware results and limitations. A target compile alone is not an installable release.
- Keep unvalidated ELF/BIN outputs in development CI, not as ordinary installable firmware downloads. Any experimental release needs explicit review and a clear pre-release designation.
- Release only reviewed assets from this clean public repository. Never publish proprietary vendor dumps, private device identifiers, private research artifacts or unreviewed archive history.

Reviewed FM-1 archive pre-releases are listed on [GitHub Releases](https://github.com/zentreq/occean/releases); see the [collection index](../releases/fm1-import/README.md) for the exact versions and exclusions. These third-party experimental packages do not release the planned OCCEAN personalities or establish compatibility with untested hardware. The illustrative GRAIN filename above remains an example, not a released file.


## Preparing a draft release

Use the [release helper](../tools/packaging/release_assets.py) on a local directory containing only explicitly reviewed, native firmware assets and their notices. The helper does not build, parse, license-audit or hardware-test firmware. The manifest is a record of completed manual gates, not a way to bypass them.

The compatibility JSON has a top-level version string and an assets array. Each entry supplies filename, personality, device_slug, optional board_revision_slug, device, board_revisions (list), package_format, tested_updater, source_commit (full public SHA), build_provenance, validation_status (hardware-validated or reviewed-experimental), installation_notes, recovery_notes, unsupported_variants, review_evidence, license_notices (list of named LICENSE/NOTICE text files), sha256, byte_length, public_review_approved, native_package_verified, recovery_reviewed. Set the three approval flags true only after actual review. Experimental assets require a prerelease version. SHA256SUMS.txt covers firmware assets, referenced notices and compatibility.json, sorted by filename in standard sha256sum format. Raw flash dumps and unvalidated application binaries are not release assets.

```sh
python3 tools/packaging/release_assets.py /path/to/reviewed-assets 0.1.0
# After review, authenticated GitHub CLI can upload an unpublished draft:
python3 tools/packaging/release_assets.py /path/to/reviewed-assets 0.1.0 --create-draft --target PUBLIC_RELEASE_COMMIT_SHA
```

The draft command checks that source and target commits are accessible in the public OCCEAN repository. It uploads the explicitly listed individual assets, not a ZIP or arbitrary folder contents. Inspect the uploaded asset bytes and evidence, then publish the draft manually on GitHub. No credentials are embedded in the helper. Run tests with `python3 tools/packaging/test_release_assets.py`; test fixtures are synthetic, not firmware.
