# SPDX-License-Identifier: MIT
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import unittest

from check_public_tree import review, review_text


class PublicTreeTests(unittest.TestCase):
    def test_links(self):
        paths = {"README.md", "docs/a b.md"}
        body = "[Home](../README.md#overview) [local](a%20b.md) [dir](../docs/) [web](https://example.org)"
        self.assertEqual(list(review_text("docs/index.md", body, paths)), [])
        for bad in ("gone.md", "../../README.md", "A%20b.md"):
            self.assertTrue(list(review_text("docs/index.md", f"[bad]({bad})", paths)))

    def test_action_and_standard(self):
        name = ".github/workflows/check.yml"
        self.assertTrue(list(review_text(name, "- uses: actions/checkout@v4", set())))
        self.assertFalse(list(review_text(name, "- uses: owner/action@" + "a" * 40, set())))
        self.assertTrue(list(review_text("AGENTS.md", "# Local", set())))

    def test_project_keeps_local_structure(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / "README.md").write_text("[Local](evidence/measurement.bin)")
            (root / "AGENTS.md").write_text("[Standard](https://github.com/zentreq/occean#principles)")
            (root / "evidence").mkdir()
            (root / "evidence/measurement.bin").write_bytes(b"fixture")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            self.assertEqual(review(root, public=False), [])
            self.assertTrue(review(root, public=True))
            (root / "AGENTS.md").write_text("[Wrong](docs/standard.md)")
            self.assertIn("AGENTS.md must link to the ZenTreq standard", review(root, public=False))

    def test_never_echo_credentials(self):
        dummy = "ghp_" + "Z" * 36
        errors = list(review_text("script.sh", dummy, set()))
        self.assertEqual(errors, ["Review possible credential in script.sh"])


if __name__ == "__main__":
    unittest.main()
