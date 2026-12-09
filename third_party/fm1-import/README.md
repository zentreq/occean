# Reviewed FM-1 source overlays

These are selected, reviewed source overlays and exact build recipes for the FM-1 packages imported from my development/testing session. No private Git history, device backup, binary firmware or research capture is tracked here. Third-party source retains its original licenses; the firmware is not relicensed under OCCEAN's default MIT license.

`releases/fm1-import/catalog.json` records every package, its original SHA-256/identity, precise public base and ordered overlays. All packages are experimental pre-releases. The distribution filename is an alias; embedded firmware names, versions and native bytes are retained.

## Reproduce the packages

Use the public source commit of this release. For each family, clone the catalog's public repository at its full commit SHA into `work/source`. Use the pinned JieLi Linux toolchain and packaging SDK obtained by `tools/fetch-build-inputs.py`; fetch the pinned Bluetooth SDK with the checked-out upstream's `tools/ci_fetch_bt_sdk.sh`. The toolchain archive and SDK inputs are hash-checked. Set JIELI_TOOLCHAIN, AC79_SDK and AC79_BT_SDK as shown in `.github/workflows/fm1-reviewed-releases.yml`, then run:

```sh
python3 tools/packaging/build_fm1_import.py 144
```

Use `143` or `dual6` for the other public source pins. The script applies each entry's overlays in order, compiles with its original release metadata and unmodified target guards, parses the resulting native package, verifies the reviewed OTA-loader hash and requires the complete firmware SHA-256 to reproduce the recovered original. It generates per-release compatibility.json, SHA256SUMS.txt and applicable notices. A mismatch prevents publication. Ten packages are included; incidental SMK-37/non-BT outputs are outside this FM-1 Bluetooth collection.

The original public bases provide complete source and source-level dependency/build notices:

- PlayLoop 1.4.3: PerplexOn/playloop-fm at 6f60aaf683c0505c5b309fd4bba4170544826f42.
- PlayLoop 1.4.4: PerplexOn/playloop-fm at 7d306f180f16190e5439d2ff36907dd5d7139b02.
- Dual6 integration base: zentreq/playloop-fm at 143b7aa432605b2471d7549e86852e6fdcdcf42a, followed by the reviewed complete dual6-recovery overlay. Explicit reverse overlays reproduce the older diagnostic and baseline production code. No private repository or private commit reference is needed.

The PlayLoop app and retained BLE changes are GPL-3.0-only. felucca-bsp retains MPL-2.0 notices. JieLi AC79 SDK libraries/packaging files retain Apache-2.0 notices. See the accompanying license texts and NOTICE files, including original attribution. No vendor firmware dump is included.

## Review and hardware limits

I verified the recovered exact files' native FWSC envelope/table/payload CRCs, AC791N chip, model identity, application-slot layout, generated flash image, entry point and reviewed loader bytes before preparing this collection. The release workflow repeats these checks on rebuilt files and freshly downloaded uploaded assets. It publishes only after all ten files reproduce their original hashes. The publication was explicitly requested; automated upload checks supplement this completed review.

Per-asset notes distinguish limited physical results from host/target checks. Original upstream clock-role behavior is preserved by the independent 1.4.x candidates; the older dual6 branch uses the experimental peripheral clock policy. The 27/27 dual6 result is not reassigned to other binaries. PCB revisions, exact installed-hash readback, long-term audio phase and general hardware qualification are not established by this collection.

## Blocked FOMAJAM binaries

The two recovered files `fomajam-bt-0.1.12.fwsc` and `fomajam-bt-0.1.12-tsfix1.fwsc` pass native/integrity checks but are withheld. FOMAJAM's pinned [licensing notes](https://github.com/konsumer/fomajam/blob/bf21d39510f9d38752560c17f2fba93639ccfcc0/LICENSING.md#the-rom-drum-machine-recordings) explicitly say the ROM drum recordings come from a source with no stated license and are embedded in FWSC files. Permission for redistribution of those recordings has not been established. A pre-release label does not resolve that release gate. The blocked entries and exact hashes remain documented in the catalog; no FOMAJAM binary or ROM recordings are copied into this repository or its releases.
