# SPDX-License-Identifier: MIT
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from release_assets import validate

class ReleaseAssetsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.version = "0.1.0"
        self.name = "occean-grain-galaxia-0.1.0.fwsc"
        self.data = b"synthetic test bytes -- not firmware"
        self.entry = {
            "filename": self.name, "personality": "grain",
            "device_slug": "galaxia", "device": "synthetic target",
            "board_revisions": ["test revision"], "package_format": "FWSC",
            "tested_updater": "synthetic", "build_provenance": "synthetic",
            "validation_status": "hardware-validated", "installation_notes": "test",
            "recovery_notes": "test", "unsupported_variants": "test",
            "review_evidence": "test", "license_notices": ["LICENSE-test.txt"],
            "source_commit": "a" * 40, "public_review_approved": True,
            "native_package_verified": True, "recovery_reviewed": True,
            "sha256": hashlib.sha256(self.data).hexdigest(),
            "byte_length": len(self.data)
        }
        (self.root / self.name).write_bytes(self.data)
        (self.root / "LICENSE-test.txt").write_text("synthetic license")

    def manifest(self, entries=None):
        (self.root / "compatibility.json").write_text(json.dumps({
            "version": self.version, "assets": [self.entry] if entries is None else entries
        }))
        names = [self.name, "LICENSE-test.txt", "compatibility.json"]
        (self.root / "SHA256SUMS.txt").write_text("".join(
            hashlib.sha256((self.root / n).read_bytes()).hexdigest() + "  " + n + "\n"
            for n in sorted(names)))

    def test_valid(self):
        self.manifest()
        names, commits, pre = validate(self.root, self.version)
        self.assertIn(self.name, names)
        self.assertEqual(commits, {"a" * 40})
        self.assertFalse(pre)

    def test_empty(self):
        self.manifest([])
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_changed_bytes(self):
        self.manifest()
        (self.root / self.name).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_no_review(self):
        self.entry["public_review_approved"] = False
        self.manifest()
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_no_recovery(self):
        self.entry["recovery_reviewed"] = False
        self.manifest()
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_raw_dump(self):
        self.entry["package_format"] = "raw flash dump"
        self.manifest()
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_experimental_stable(self):
        self.entry["validation_status"] = "reviewed-experimental"
        self.manifest()
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

    def test_checksum(self):
        self.manifest()
        (self.root / "SHA256SUMS.txt").write_text("")
        with self.assertRaises(ValueError):
            validate(self.root, self.version)

if __name__ == "__main__":
    unittest.main()
