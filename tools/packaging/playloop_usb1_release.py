#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Reproduce, inspect and package the reviewed PlayLoop FM-1 USB recovery prerelease."""
import argparse
import binascii
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import struct
import subprocess
import tarfile
import urllib.request

from release_assets import validate

VERSION = "1.2.1-usb1"
NAME = f"occean-playloop-fm1-{VERSION}.fwsc"
SOURCE_NAME = f"SOURCE-playloop-fm1-{VERSION}.tar.gz"
BASE = "2d6189b8939024ac44c8d4edf33a0fa32963da41"
UPSTREAM = "https://github.com/PerplexOn/playloop-fm"
EXPECTED = "13d8834067ad66116aa684a2fd2b9ccda63f8b89988eac7f76ba52261de4c19e"
PATCH_SHA = "1aa3ad2a56449e821031c35867f07b095c9166a0d2304d87ecc24a60b3a0253f"
TC_NAME = "jieli-linux-toolchains-20260730.1"
TC_SHA = "a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd"
SDK_REV = "d179b4484759423312073f5fbb232501aa491047"
SDK_FILES = {
    "cpu/wl82/tools/uboot.boot": "4e3b4c220dc96641cb5a723f41e68ce41d5261ae9434bb33fbd7f2c59976ded4",
    "cpu/wl82/tools/cfg_tool.bin": "276579954f076886a6a7694f65dc71c034a63a2c204b76749065c0ac7b010d1b",
    "cpu/wl82/tools/cfg/eq_cfg_hw.bin": "41167491bffed4651750719c973d2758adeb9021a5670d02d6a53c85ed80ea7d",
}
ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "releases/playloop-fm1" / VERSION


def digest(data):
    return hashlib.sha256(data).hexdigest()


def crc(data):
    return binascii.crc_hqx(data, 0)


def decode(data, key=0xffff):
    out = bytearray()
    for value in data:
        out.append(value ^ (key & 255))
        key = ((key << 1) ^ (0x1021 if key & 0x8000 else 0)) & 65535
    return bytes(out)


def jlfs(data, offset):
    h = data[offset:offset+32]
    if len(h) != 32 or crc(h[2:]) != int.from_bytes(h[:2], "little"):
        raise ValueError("Invalid JLFS header")
    _, check, address, size, flags, _, index, name = struct.unpack("<HHIIBBH16s", h)
    return dict(name=name.split(b"\0")[0].decode("ascii"), crc=check,
                address=address, size=size, flags=flags, index=index)


def inspect_native(path):
    raw = path.read_bytes()
    if len(raw) != 610286 or digest(raw) != EXPECTED:
        raise ValueError("Firmware is not the exact reviewed native FWSC")
    markers = [raw[i*48+47] for i in range(20)]
    identity = "".join(chr((m-i-1) & 255) for i, m in enumerate(markers) if m != 0x7d)
    if identity != "FM-1_97010201":
        raise ValueError("Wrong firmware identity")
    image = b"".join(raw[i*48:i*48+47] for i in range(20)) + raw[960:]
    h = decode(image[:64])
    total, count = struct.unpack_from("<IH", h, 4)
    if crc(h[2:]) != int.from_bytes(h[:2], "little") or total != len(image) or count != 2:
        raise ValueError("Invalid native FWSC header")
    if h[16:32].split(b"\0")[0] != b"AC791N":
        raise ValueError("Wrong chip target")
    table = image[64:64+count*80]
    if crc(table) != int.from_bytes(h[2:4], "little"):
        raise ValueError("Invalid FWSC directory CRC")
    files, spans = {}, []
    for i in range(count):
        entry = decode(table[i*80:(i+1)*80])
        kind, _, check, _, offset, size, _ = struct.unpack_from("<HHHHIII", entry)
        name = entry[64:80].split(b"\0")[0].decode("ascii")
        if (offset < 64+count*80 or offset+size > len(image)
                or any(offset < end and offset+size > start for start, end in spans)
                or int.from_bytes(entry[24:28], "little") != 0):
            raise ValueError("Invalid FWSC payload layout")
        spans.append((offset, offset+size))
        body = image[offset:offset+size]
        if crc(body) != check or (name, kind) not in (("flash.bin", 0), ("ota.bin", 100)):
            raise ValueError("Invalid FWSC payload CRC/type")
        files[name] = body
    if set(files) != {"flash.bin", "ota.bin"} or len(files["flash.bin"]) != 0x93000:
        raise ValueError("Unexpected flash layout")
    flash = files["flash.bin"]
    top = [jlfs(decode(flash[i:i+32]), 0) for i in range(32, 160, 32)]
    config = next(item for item in top if item["name"] == "isd_config.ini")
    data = flash[config["address"]:config["address"]+config["size"]]
    if crc(data) != config["crc"] or crc(data[:32]) != int.from_bytes(data[32:34], "little"):
        raise ValueError("Invalid chip-key configuration CRC")
    threshold = sum(data[:16]) & 255
    threshold = 0xaa if threshold >= 0xe0 else 0x55 if threshold <= 0x10 else threshold
    key = sum(1 << i for i in range(16) if (data[16+i] ^ data[15-i]) < threshold)
    app_base = next(item["address"] for item in top if item["name"] == "app_dir_head")
    if key != 0x980f or app_base != 0x4000:
        raise ValueError("Unexpected application key/layout")
    encoded = flash[app_base:]
    area = b"".join(decode(encoded[i:i+32], key ^ (i >> 2)) for i in range(0, len(encoded), 32))
    master = jlfs(area, 0)
    if master["size"] > len(area) or crc(area[32:master["size"]]) != master["crc"]:
        raise ValueError("Invalid application-area CRC")
    app = jlfs(area, 32)
    code = area[app["address"]:app["address"]+app["size"]]
    if (app["name"] != "app.bin" or app["size"] != 581564 or crc(code) != app["crc"]
            or digest(code[:164268]) != "df39202d2637360e73ba0475c30ca55b7249bd07de9d4f0f32ba9cb9b4a815b6"
            or set(code[164268:]) != {255}):
        raise ValueError("Wrong application bytes, slot or padding")
    loader = files["ota.bin"]
    item = jlfs(loader, 0)
    if (item["name"] != "usb_hid_ota.bin" or item["address"] != 32
            or item["address"]+item["size"] != len(loader)
            or crc(loader[32:]) != item["crc"]):
        raise ValueError("Invalid OTA loader container")
    return dict(identity=identity, chip="AC791N", metadata_blocks=20,
                flash_bytes=len(flash), app_offset=app_base, app_image_bytes=164268,
                app_slot_bytes=581564, loader_bytes=len(loader),
                header_directory_payload_app_loader_crcs="passed")


def fetch(url, path, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and digest(path.read_bytes()) == expected:
        return
    for attempt in range(3):
        try:
            data = urllib.request.urlopen(url, timeout=60).read()
            if digest(data) != expected:
                raise ValueError("Build input SHA-256 mismatch")
            path.write_bytes(data)
            return
        except Exception:
            if attempt == 2:
                raise


def inputs(root):
    archive = root / (TC_NAME + ".tar.xz")
    fetch("https://jl-update.oss-cn-shenzhen.aliyuncs.com/" + archive.name, archive, TC_SHA)
    with tarfile.open(archive) as source:
        if any(PurePosixPath(item.name).parts[0] != TC_NAME for item in source.getmembers()):
            raise ValueError("Unexpected toolchain layout")
        source.extractall(root, filter="data")
    for name, sha in SDK_FILES.items():
        fetch(f"https://raw.githubusercontent.com/amitv87/fw-AC79_AIoT_SDK/{SDK_REV}/{name}",
              root / "ac79-sdk" / name, sha)
    print("All pinned toolchain/SDK hashes verified.")


def stage(source, firmware, output, commit, run_url):
    inspection = inspect_native(firmware)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source).decode().strip() != BASE:
        raise ValueError("Unexpected public upstream source commit")
    changes = subprocess.check_output(["git", "diff", "--binary"], cwd=source)
    if digest(changes) != PATCH_SHA or digest((RECIPE / "usb-recovery.patch").read_bytes()) != PATCH_SHA:
        raise ValueError("Source changes differ from the reviewed patch")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(firmware, output / NAME)
    notices = {
        "LICENSE-GPL-3.0.txt": source / "LICENSE",
        "LICENSE-MPL-2.0.txt": source / "firmware/bsp/LICENSE",
        "LICENSE-Apache-2.0.txt": Path("/usr/share/common-licenses/Apache-2.0"),
        "NOTICE-BSP.txt": source / "firmware/bsp/NOTICE",
    }
    for name, path in notices.items():
        shutil.copyfile(path, output / name)
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=source).decode().split("\0")
    with tarfile.open(output / SOURCE_NAME, "w:gz") as archive:
        for name in names:
            if name:
                archive.add(source / name, arcname=f"playloop-{VERSION}/" + name, recursive=False)
        for path in (RECIPE / "usb-recovery.patch", RECIPE / "README.md", Path(__file__)):
            archive.add(path, arcname="occean-build-recipe/" + path.name, recursive=False)
    entry = dict(
        filename=NAME, personality="playloop", device_slug="fm1", device="M-VAVE FM-1",
        board_revisions=["AC791N/WL82 FM-1 platform; exact PCB revision not recorded (experimental)"],
        package_format="Native 20-marker FWSC; AC791N; FM-1_97010201",
        tested_updater="Upstream FM-1 tools/fm1_install.py reviewed; exact build not flashed in this release review.",
        source_commit=commit, upstream_source_commit=BASE,
        build_provenance=[
            f"Public source: {UPSTREAM}/tree/{BASE}",
            f"Reviewed patch SHA-256: {PATCH_SHA}",
            f"JieLi clang 4.0.1 archive {TC_NAME}; SHA-256 {TC_SHA}",
            f"AC79 SDK {SDK_REV}; all three packaged Apache-2.0 inputs SHA-256 pinned",
            f"Reproducible build and verification: {run_url}",
        ],
        validation_status="reviewed-experimental",
        installation_notes=[
            "FM-1 only. Export settings/patterns and keep a known-working FM-1 package before testing.",
            f"Use the pinned upstream USB-MIDI installer: python3 tools/fm1_install.py {NAME}",
            "Leave USB host mode before connecting the FM-1 to the computer for installation.",
            "For pad testing select GRID and SYNC OFF; verify playback, cold start and unplug/replug.",
        ],
        recovery_notes=[
            "Normal rollback: pinned upstream installer with an official FM-1 V15/V16 package obtained from M-VAVE.",
            f"Emergency recovery source reviewed: {UPSTREAM}/blob/{BASE}/firmware/bsp/tools/fm1_rescue.py",
            "Emergency recovery checks the official V15 hash, chip key, flash type and supported flash IDs; backs up flash before writes and preserves the protected head.",
            "Recovery is source-reviewed, not physically exercised for this exact build; official stock payloads are not redistributed here.",
        ],
        unsupported_variants=[
            "SMC-PAD, SMC-PAD Pocket and Donner Starrypad are controllers, not firmware targets of this image.",
            "Pocket AMP/Fame URM Tour FX and all non-FM-1 devices.",
            "Other chip/flash layouts and unidentified board modifications.",
        ],
        review_evidence=[
            "Public upstream source, focused reset/recovery patch, licensing, installation and recovery code reviewed for this experimental publication.",
            "Native format, identity, flash layout, application bytes/padding and all relevant CRCs independently inspected.",
            "USB host/audio/device/loader sanitizer regressions, pad/grid/drum/sync simulators and firmware memory/MMIO checks run before publication.",
            "Exact firmware SHA-256 must reproduce the previously verified bytes.",
            "No on-device validation of 1.2.1-usb1 is claimed; USB timing fix remains experimental.",
        ],
        license_notices=sorted(notices), public_review_approved=True,
        native_package_verified=True, recovery_reviewed=True,
        sha256=EXPECTED, byte_length=610286, native_inspection=inspection,
        hardware_validation="Not performed for this exact build; no board revision or hardware qualification invented.",
    )
    source_asset = dict(filename=SOURCE_NAME, sha256=digest((output / SOURCE_NAME).read_bytes()),
                        byte_length=(output / SOURCE_NAME).stat().st_size,
                        purpose="Complete corresponding public upstream source with reviewed patch; no git history or private research.")
    manifest = dict(version=VERSION, assets=[entry], corresponding_source=source_asset)
    (output / "compatibility.json").write_text(json.dumps(manifest, indent=2) + "\n")
    files = [NAME, "compatibility.json", *notices]
    (output / "SHA256SUMS.txt").write_text("".join(
        digest((output / name).read_bytes()) + "  " + name + "\n" for name in sorted(files)))
    verify(output)


def verify(root):
    files, _, pre = validate(root, VERSION)
    if not pre:
        raise ValueError("This reviewed experimental build must remain a prerelease")
    manifest = json.loads((root / "compatibility.json").read_text())
    source = manifest["corresponding_source"]
    if (source["filename"] != SOURCE_NAME or digest((root / SOURCE_NAME).read_bytes()) != source["sha256"]
            or (root / SOURCE_NAME).stat().st_size != source["byte_length"]):
        raise ValueError("Corresponding-source checksum/length mismatch")
    if {p.name for p in root.iterdir()} != set(files) | {SOURCE_NAME}:
        raise ValueError("Unreviewed extra release asset")
    inspect_native(root / NAME)
    with tarfile.open(root / SOURCE_NAME) as archive:
        members = archive.getmembers()
        if any(PurePosixPath(m.name).is_absolute() or ".." in PurePosixPath(m.name).parts
               or m.issym() or m.islnk() for m in members):
            raise ValueError("Unsafe corresponding-source archive")
        included = {m.name for m in members}
        if f"playloop-{VERSION}/firmware/bsp/chip/usb_host.c" not in included:
            raise ValueError("Incomplete corresponding source")
    print("Exact native FWSC, metadata, checksum set, licenses and corresponding source verified.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    c = commands.add_parser("inputs")
    c.add_argument("directory", type=Path)
    c = commands.add_parser("stage")
    c.add_argument("--source", type=Path, required=True)
    c.add_argument("--firmware", type=Path, required=True)
    c.add_argument("--output", type=Path, required=True)
    c.add_argument("--commit", required=True)
    c.add_argument("--run-url", required=True)
    c = commands.add_parser("verify")
    c.add_argument("directory", type=Path)
    a = p.parse_args()
    if a.command == "inputs":
        inputs(a.directory.resolve())
    elif a.command == "stage":
        stage(a.source.resolve(), a.firmware.resolve(), a.output.resolve(), a.commit, a.run_url)
    else:
        verify(a.directory.resolve())


if __name__ == "__main__":
    main()
