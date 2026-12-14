<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Pocket AMP firmware 011: backup validation

Recorded **14 December 2026**. This is a hardware-research observation for one owner-reported M-VAVE Pocket AMP. PCB revision and silicon markings were not inspected. It is not an OCCEAN firmware release, installation procedure or declaration of hardware support.

## Observations

| Item | Result and scope |
| --- | --- |
| Stock identity | `Pocket AMP_011`, recorded by the backup manifest and found twice in the decoded application |
| Host software reported by owner | Pocket Updater 0.3.33 over USB; backup manifest records IOUSBHost transport and helper version 0.3.3 |
| Initial detection | Initially not detected; owner reports detection succeeded after restart. Restart target and diagnostic logs were not supplied, so the cause is unknown |
| Full backup | Two 1,048,576-byte reads were byte-identical and matched their manifest SHA-256 |
| Internal structure | Flash/root-directory, boot-bank, application and configuration/resource CRC checks passed |
| Existing structural profile | Application base, entry point, application slot and protected-region boundaries match the inspected Pocket AMP/Pendel profile |
| Physical restoration, firmware installation, audio or MIDI/LED validation | Not demonstrated by this artifact or observation |

The raw stock identity is retained verbatim. The app's formatting convention renders `_011` as `0.11`; the number alone does not establish chronology or compatibility with other Pocket AMP firmware series. An owner-added unit label is not a PCB revision or a distinct firmware model.

## Observed geometry

End addresses are exclusive. These are directory-derived allocations, not measured peripheral wiring or proof that another board revision uses the same geometry.

| Region | Start | End | Size |
| --- | --- | --- | --- |
| Boot and chip configuration region | `0x000000` | `0x004000` | 16 KiB |
| Application and resources | `0x004000` | `0x0A5000` | 644 KiB |
| `VM` | `0x0A5000` | `0x0BD000` | 96 KiB |
| `BTIF` | `0x0BD000` | `0x0BE000` | 4 KiB |
| `OTP` | `0x0BE000` | `0x0BF000` | 4 KiB |
| `USR` | `0x0BF000` | `0x0FF000` | 256 KiB |
| `key_mac` | `0x0FF000` | `0x100000` | 4 KiB |

The `PRCT` directory descriptor covers `0x000000`–`0x0A5000` and overlaps the boot/application rows; it is not additional capacity. The application entry point is `0x02000120`, with the decoded application file at flash offset `0x004120`, length `0xA0024`.

## Method and compatibility limits

The archive was examined without connecting to a device or executing its contents. Checks covered ZIP integrity and member types/paths, manifest format and pinned reader, exact file lengths, equality, SHA-256, JLFS headers and content CRCs. The boot bank header and payload were descrambled independently before validating the complete boot-file CRC. Application data was decoded using the configuration-derived SFC parameters. Standard CRC-16/CCITT calculation used initial value zero. No protected-region contents were published.

The analysis method follows the MIT-licensed, pinned [JLFS and boot-container reference](https://github.com/kagaimiq/jl-misctools/blob/0a5b12db0ef38f3042acffbe2452730a37fd2405/firmware/fwunpack_newfw.py), [ENC/SFC routines](https://github.com/kagaimiq/jl-misctools/blob/0a5b12db0ef38f3042acffbe2452730a37fd2405/firmware/jltech/cipher.py) and [configuration-key format](https://github.com/kagaimiq/jl-misctools/blob/0a5b12db0ef38f3042acffbe2452730a37fd2405/firmware/jltech/chipkeybin.py). The exact unit's private archive and fingerprints are not distributed here, so this public repository alone cannot independently reproduce validation against those exact bytes.

The inspected [0.3.33 identity policy](https://github.com/zentreq/pocket-updater/blob/409c7e338f0abbb8c248d41d5e75ecd49b6c781a/tools/PocketFXSwift/Sources/Protocol.swift) already recognizes three-digit `Pocket AMP_` stock identities. Identification/backup acceptance and firmware-install admission are separate rules: the initial custom Pocket FX path in that snapshot specifically accepts stock `Pocket AMP_105` or existing custom/Pendel identities. Matching this memory map does not add `_011` to that admission rule.

Equal reads and passing CRCs establish consistent files with internally coherent structures. They do not independently prove acquisition provenance, exact board revision, interchangeability of device-specific data, bootability after restoration or compatibility with another unit's firmware. No updater admission, installation capability or recovery status was changed by this documentation.
