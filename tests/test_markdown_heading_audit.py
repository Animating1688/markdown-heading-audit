import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "markdown_heading_audit",
    ROOT / "scripts" / "markdown_heading_audit.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class HeadingAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_structure(self):
        path = self.write("ok.md", "# Title\n\n## Section\n\n### Detail\n")
        report = MODULE.audit_file(path)
        self.assertEqual(report.issues, [])
        self.assertEqual(report.headings_found, 3)

    def test_skipped_level(self):
        path = self.write("skip.md", "# Title\n\n### Too deep\n")
        report = MODULE.audit_file(path)
        self.assertEqual(report.issues[0].code, "skipped-level")

    def test_empty_heading(self):
        path = self.write("empty.md", "# \n")
        report = MODULE.audit_file(path)
        self.assertEqual(report.issues[0].code, "empty-heading")

    def test_multiple_h1(self):
        path = self.write("h1.md", "# One\n\n# Two\n")
        report = MODULE.audit_file(path)
        self.assertIn("multiple-h1", {issue.code for issue in report.issues})

    def test_duplicate_heading(self):
        path = self.write("dup.md", "# Title\n\n## Notes\n\n## Notes\n")
        report = MODULE.audit_file(path)
        self.assertIn("duplicate-heading", {issue.code for issue in report.issues})

    def test_code_block_ignored(self):
        path = self.write("code.md", "# Title\n\n```md\n# Fake\n### Jump\n```\n")
        report = MODULE.audit_file(path)
        self.assertEqual(report.issues, [])
        self.assertEqual(report.headings_found, 1)


if __name__ == "__main__":
    unittest.main()
