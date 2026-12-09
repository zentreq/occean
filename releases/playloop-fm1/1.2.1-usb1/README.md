# PlayLoop FM-1 1.2.1-usb1 — experimental release review

Archived experimental build prepared on 2026-12-06 from PlayLoop v1.2.1.

This is an OCCEAN-hosted experimental build of **PlayLoop FM for the M-VAVE FM-1**,
with upstream attribution preserved. It is not firmware for the connected pad.
The native package's contents and internal identity are unchanged by its OCCEAN filename.

## Public source and focused change

- Base: [PlayLoop v1.2.1, 2d6189b](https://github.com/PerplexOn/playloop-fm/tree/2d6189b8939024ac44c8d4edf33a0fa32963da41).
- Reset/recovery strategy: [felucca-bsp 503f5099](https://github.com/hugelton/felucca-bsp/commit/503f5099fcae6de4220f931a5a9701c782622990).
- Reviewed patch: usb-recovery.patch, SHA-256
  1aa3ad2a56449e821031c35867f07b095c9166a0d2304d87ecc24a60b3a0253f.

The root USB reset is 50 ms, followed by 100/200/400/800/1600 ms of recovery
when the first descriptor request remains unanswered. Attempts stop once the root
answers; five exhausted silent-device attempts are not multiplied by the outer
retry loop. This is a candidate fix for intermittent controller startup.

## Review and validation limits

Publication review covers public source and patch scope, GPL-3.0/MPL-2.0/Apache-2.0
obligations, native FWSC identity and flash layout, installation and recovery code.
The package parser is independent of the builder and checks header/directory/payload
CRCs, the application and FF padding, and the OTA loader container.

The release workflow rebuilds using SHA-256 pinned toolchain/SDK inputs, runs USB
sanitizer and simulator tests, checks firmware memory/MMIO limits, and requires the
exact previously verified native-package SHA-256:
13d8834067ad66116aa684a2fd2b9ccda63f8b89988eac7f76ba52261de4c19e.
It creates a draft first, downloads and verifies every uploaded asset, and only
then publishes a **prerelease**, without making it the latest stable release.

This exact build has not been hardware-qualified. PCB revision is not recorded.
Audio stability, stereo/headroom, transitions, worst-case callback timing and the
USB recovery behavior still require on-device validation. Failed enumeration can
block the main loop for several seconds while interrupts continue.

## Installation and recovery

Export settings/patterns and keep a known-working FM-1 package before testing.
Leave USB host mode, connect the FM-1 to the computer, and use the pinned public
tools/fm1_install.py USB-MIDI installer with the native FWSC. Its Python
dependencies are mido and python-rtmidi. For pad testing use GRID and SYNC OFF.

Normal rollback uses that installer with an official FM-1 V15/V16 file obtained
from M-VAVE. The pinned upstream firmware/bsp/tools/fm1_rescue.py is the emergency
path for supported FM-1 chip/flash combinations; its stock-file hash, chip/flash
gates, full backup before writes and protected-head handling were source-reviewed.
That recovery path was not physically exercised in this release review.

Release assets include the individually downloadable native FWSC, compatibility
metadata, checksums, license notices and complete corresponding source. The source
archive's checksum and length are bound by compatibility.json; native firmware,
metadata and notices are listed in SHA256SUMS.txt using the repository validator's
exact format. No proprietary stock firmware, pad firmware, private research or
private repository history is published.
