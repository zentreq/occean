# Firmware release downloads

OCCEAN publishes individually downloadable, native device update packages as GitHub Release assets. A ZIP bundle is optional and must never be the sole firmware download. GitHub's automatic source archives are separate from firmware assets.

## Naming and metadata

Use `occean-<personality>-<device>[-<board-revision>]-<version>.<native-extension>`, with lowercase stable slugs and semantic versions. Use .fwsc where required by a verified M-VAVE update path; retain other native extensions where appropriate. Example (illustrative, not a released file): `occean-grain-galaxia-0.1.0.fwsc`. Do not rename raw application .bin or .elf to .fwsc.

Each release includes SHA256SUMS.txt and compatibility.json with per-asset filename, SHA-256, byte length, device/model, board revisions, package format, tested updater, source commit, build/toolchain provenance, validation status and installation/recovery notes. Document unsupported variants and known limitations. Include applicable license notices.

## Release gate

- Build the device-specific native update package from reviewed source and legally distributable dependencies.
- Verify format, checksums, identity, flash layout and package contents; independently verify the exact downloadable file.
- Establish target compatibility and a recovery path; document actual hardware results and limitations. A target compile alone is not an installable release.
- Keep unvalidated ELF/BIN outputs in development CI, not as ordinary installable firmware downloads. Any experimental release needs explicit review and a clear pre-release designation.
- Release only reviewed assets from this clean public repository. Never publish proprietary vendor dumps, private device identifiers, private research artifacts or unreviewed archive history.

There are no installable OCCEAN releases at the time of writing. Examples are not download links or claims of device compatibility.
