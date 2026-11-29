"""F13 (BTD part): the archived prototype says so everywhere a reader lands."""
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class ArchivedTests(unittest.TestCase):
    def test_archive_notice_at_top(self):
        for name in ("README.md", "SKILL.md"):
            head = "\n".join((REPO / name).read_text(encoding="utf-8").splitlines()[:15]).lower()
            with self.subTest(name):
                self.assertIn("archived", head)
                self.assertIn("not tax", head)

    def test_archived_md_exists(self):
        self.assertTrue((REPO / "ARCHIVED.md").exists())

    def test_notice_names_the_renamed_successor(self):
        for name in ("README.md", "SKILL.md", "ARCHIVED.md"):
            t = (REPO / name).read_text(encoding="utf-8")
            with self.subTest(name):
                self.assertIn("virgil-gate", t)
                self.assertNotIn("action-gate", t)


if __name__ == "__main__":
    unittest.main()
