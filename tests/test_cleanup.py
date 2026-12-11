import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import cleanup  # noqa: E402


class TestCleanup(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_case_insensitive_and_multipart_extensions(self):
        (self.root / "report.PDF").write_text("pdf", encoding="utf-8")
        (self.root / "photo.JPG").write_text("jpg", encoding="utf-8")
        (self.root / "backup.TAR.GZ").write_text("tgz", encoding="utf-8")
        (self.root / "setup.ps1").write_text("ps1", encoding="utf-8")
        (self.root / "installer.iso").write_text("iso", encoding="utf-8")
        (self.root / "unknown.xyz").write_text("keep", encoding="utf-8")

        moved = cleanup.organize(self.root, cleanup.DOWNLOADS_CATEGORIES)

        self.assertEqual(moved, 5)
        self.assertTrue((self.root / "PDFs" / "report.PDF").exists())
        self.assertTrue((self.root / "Images" / "photo.JPG").exists())
        self.assertTrue((self.root / "Archives" / "backup.TAR.GZ").exists())
        self.assertTrue((self.root / "Scripts" / "setup.ps1").exists())
        self.assertTrue((self.root / "Disc Files" / "installer.iso").exists())
        self.assertTrue((self.root / "unknown.xyz").exists())

    def test_collision_renames_instead_of_overwriting(self):
        (self.root / "PDFs").mkdir()
        (self.root / "PDFs" / "report.pdf").write_text("old-pdf", encoding="utf-8")
        (self.root / "report.pdf").write_text("new-pdf", encoding="utf-8")

        (self.root / "Archives").mkdir()
        (self.root / "Archives" / "bundle.tar.gz").write_text("old-gz", encoding="utf-8")
        (self.root / "bundle.tar.gz").write_text("new-gz", encoding="utf-8")

        moved = cleanup.organize(self.root, cleanup.BASE_CATEGORIES)

        self.assertEqual(moved, 2)
        self.assertEqual((self.root / "PDFs" / "report.pdf").read_text(encoding="utf-8"), "old-pdf")
        self.assertEqual((self.root / "PDFs" / "report (1).pdf").read_text(encoding="utf-8"), "new-pdf")
        self.assertEqual((self.root / "Archives" / "bundle.tar.gz").read_text(encoding="utf-8"), "old-gz")
        self.assertEqual((self.root / "Archives" / "bundle (1).tar.gz").read_text(encoding="utf-8"), "new-gz")

    def test_dry_run_does_not_move_files(self):
        (self.root / "notes.txt").write_text("hello", encoding="utf-8")

        moved = cleanup.organize(self.root, cleanup.BASE_CATEGORIES, dry_run=True)

        self.assertEqual(moved, 1)
        self.assertTrue((self.root / "notes.txt").exists())
        self.assertFalse((self.root / "Text").exists())

    def test_missing_target_directory_returns_zero(self):
        moved = cleanup.organize(self.root / "missing", cleanup.BASE_CATEGORIES)
        self.assertEqual(moved, 0)

    def test_locked_file_is_skipped_and_others_continue(self):
        (self.root / "locked.pdf").write_text("locked", encoding="utf-8")
        (self.root / "good.txt").write_text("ok", encoding="utf-8")

        real_move = cleanup.shutil.move

        def fake_move(src, dst):
            if "locked.pdf" in src:
                raise PermissionError("file is in use")
            return real_move(src, dst)

        with patch("cleanup.shutil.move", side_effect=fake_move):
            moved = cleanup.organize(self.root, cleanup.BASE_CATEGORIES)

        self.assertEqual(moved, 1)
        self.assertTrue((self.root / "locked.pdf").exists())
        self.assertTrue((self.root / "Text" / "good.txt").exists())


if __name__ == "__main__":
    unittest.main()
