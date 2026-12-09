#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Package encoding follows fm1pkg_make.py, Copyright (C) 2026 Leo Kuroshita,
# Hügelton Instruments. See third_party/fm1-import for licenses and provenance.
"""Verify native FM-1 FWSC envelopes, flash layout and reviewed OTA loaders."""
import binascii
import hashlib
from pathlib import Path
import struct


def crc(data):
    return binascii.crc_hqx(data, 0)


def enc(data, key=0xffff):
    out = bytearray(data)
    for i in range(len(out)):
        out[i] ^= key & 255
        key = ((key << 1) ^ (0x1021 if key & 0x8000 else 0)) & 0xffff
    return bytes(out)


def jlfs(data):
    if len(data) != 32 or struct.unpack_from('<H', data)[0] != crc(data[2:]):
        raise ValueError('invalid JLFS entry CRC')
    dc, offset, size, flags, reserved, index, name = struct.unpack_from('<HIIBBH16s', data, 2)
    return {'crc': dc, 'offset': offset, 'size': size, 'flags': flags,
            'name': name.split(b'\0')[0].decode('ascii')}


def verify(path, expected_identity=None, expected_loader=None):
    raw = Path(path).read_bytes()
    if len(raw) < 960:
        raise ValueError('truncated FWSC')
    identity = ''.join(chr(raw[i*48+47]-i-1) for i in range(20) if raw[i*48+47] != 0x7d)
    if expected_identity and identity != expected_identity:
        raise ValueError(f'wrong identity: {identity}')
    if not identity.startswith('FM-1_'):
        raise ValueError('not a reviewed FM-1 package')
    logical = b''.join(raw[i*48:i*48+47] for i in range(20)) + raw[960:]
    header = enc(logical[:64])
    if struct.unpack_from('<H', header)[0] != crc(header[2:]):
        raise ValueError('FWSC header CRC')
    total, count = struct.unpack_from('<IH', header, 4)
    if total != len(logical) or count != 2 or header[16:22] != b'AC791N':
        raise ValueError('FWSC geometry/chip')
    if struct.unpack_from('<H', header, 2)[0] != crc(logical[64:224]):
        raise ValueError('FWSC entry-table CRC')
    sections, ranges = {}, []
    for i in range(count):
        entry = enc(logical[64+i*80:144+i*80])
        typ, index, dc, unused, offset, size, padded = struct.unpack_from('<HHHHIII', entry)
        if index != i or offset < 0x400 or offset % 256 or size <= 0 or offset+size > total or not size <= padded < size+32:
            raise ValueError('invalid FWSC section bounds')
        data = logical[offset:offset+size]
        if crc(data) != dc or typ in sections:
            raise ValueError('FWSC payload CRC/type')
        sections[typ] = data
        ranges.append((offset, offset+size))
    if set(sections) != {0, 100} or ranges[0][1] > ranges[1][0]:
        raise ValueError('FWSC sections/overlap')
    flash, loader = sections[0], sections[100]
    if len(flash) != 0x93000:
        raise ValueError('unexpected flash image geometry')
    loader_sha = hashlib.sha256(loader).hexdigest()
    if expected_loader and loader_sha != expected_loader:
        raise ValueError('OTA loader differs from reviewed exact bytes')
    head = enc(flash[:32])
    if struct.unpack_from('<H', head)[0] != crc(head[2:]):
        raise ValueError('flash header CRC')
    top = [jlfs(enc(flash[i:i+32])) for i in range(32, 160, 32)]
    isd = next(e for e in top if e['name'] == 'isd_config.ini')
    blob = flash[isd['offset']:isd['offset']+isd['size']]
    if crc(blob) != isd['crc'] or len(blob) < 34 or crc(blob[:32]) != struct.unpack_from('<H', blob, 32)[0]:
        raise ValueError('flash configuration CRC')
    threshold = sum(blob[:16]) & 255
    threshold = 0xaa if threshold >= 0xe0 else 0x55 if threshold <= 0x10 else threshold
    key = sum(1 << i for i in range(16) if blob[16+i] ^ blob[15-i] < threshold)
    area = bytearray()
    for i in range(0, len(flash)-0x4000, 32):
        area += enc(flash[0x4000+i:0x4000+i+32], key ^ (i >> 2))
    apphead = jlfs(area[:32])
    block_size = apphead['size']
    if apphead['name'] != 'app_area_head' or block_size > len(area) or apphead['crc'] != crc(area[32:block_size]):
        raise ValueError('application area CRC/layout')
    app = jlfs(area[32:64])
    if app['name'] != 'app.bin' or app['offset'] != 0x120 or app['size'] != 0x8dfbc:
        raise ValueError('application slot layout')
    image = area[app['offset']:app['offset']+app['size']]
    if crc(image) != app['crc'] or image[:4] != bytes.fromhex('04818000'):
        raise ValueError('application CRC/entry')
    return {'identity': identity, 'byte_length': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'flash_image_bytes': len(flash), 'application_write_range': ['0x4000', '0x93000'],
            'loader_bytes': len(loader), 'loader_sha256': loader_sha,
            'application_slot_bytes': app['size'], 'verification': 'FWSC/section/flash/app CRC, bounds, chip, identity and reviewed loader'}
