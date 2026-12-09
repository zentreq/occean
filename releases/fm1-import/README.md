# FM-1 experimental firmware collection

Ten reviewed PlayLoop BT packages from my FM-1 development session are published as individual native FWSC assets. Each pre-release includes compatibility.json, SHA256SUMS.txt and applicable license notices. Names follow the OCCEAN distribution convention; the original firmware bytes, embedded versions and product identities remain unchanged.

All builds use original target guards and reproduce the recovered complete-file SHA-256. The release workflow independently downloads every uploaded file before publishing. These are experimental third-party packages, not released ETHER/HEAT/GRAIN/TIME/MOTION/FORM firmware.

| Version | Release | Free app RAM / pool | Physical scope |
| --- | --- | --- | --- |
| 1.3.1-dual6 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.3.1-dual6) | 4160 / 8192 B | Earlier integration/diagnostic/recovery results; known differences documented |
| 1.3.1-dual6-diag1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.3.1-dual6-diag1) | 4160 / 8192 B | Earlier integration/diagnostic/recovery results; known differences documented |
| 1.3.1-dual6-recovery1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.3.1-dual6-recovery1) | 4160 / 8192 B | Earlier integration/diagnostic/recovery results; known differences documented |
| 1.4.3-reference.1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.3-reference.1) | 4108 / 8208 B | Host/target checks; exact candidate physical validation pending |
| 1.4.3-sync1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.3-sync1) | 4108 / 8208 B | Host/target checks; exact candidate physical validation pending |
| 1.4.4-reference.1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.4-reference.1) | 4108 / 8204 B | Host/target checks; exact candidate physical validation pending |
| 1.4.4-source1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.4-source1) | 4108 / 8204 B | Host/target checks; exact candidate physical validation pending |
| 1.4.4-session1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.4-session1) | 4108 / 8204 B | Host/target checks; exact candidate physical validation pending |
| 1.4.4-combined1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.4-combined1) | 4108 / 8204 B | Host/target checks; exact candidate physical validation pending |
| 1.4.4-recovery1 | [Native files and checksums](https://github.com/zentreq/occean/releases/tag/v1.4.4-recovery1) | 4108 / 8204 B | Initial connection, 90/120/140 BPM changes within 3 s and Stop/Play with FOMAJAM tsfix1 |

All target PCB revisions are unrecorded; compatibility beyond the tested original FM-1 units is unverified. SMK-37 variants, other products and incidental multi-target build outputs are excluded. Firmware updater apps are not firmware and are outside this collection.

## FOMAJAM release gate

The recovered original FOMAJAM BT 0.1.12 and timestamp-fixed tsfix1 files pass package integrity checks but are withheld. Their embedded ROM drum recordings have no established redistribution license according to [upstream’s licensing notes](https://github.com/konsumer/fomajam/blob/bf21d39510f9d38752560c17f2fba93639ccfcc0/LICENSING.md#the-rom-drum-machine-recordings). Publishing requires permission covering those recordings or a separately reviewed build without them. The exact existing binaries have not been silently replaced. See the blocked entries in [catalog.json](catalog.json).

## Source and installation

[Reviewed source overlays and reproduction](../../third_party/fm1-import/README.md) · [Release policy](../../docs/firmware-releases.md). Back up projects and retain a known working compatible FWSC/updater before installing. Verify the individual firmware file against the release checksum and retain the original product identity recorded in compatibility.json. The tested updater/import scope, recovery path, unsupported variants and hardware limitations are stated for every asset.
