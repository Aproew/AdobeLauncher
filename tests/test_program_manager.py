import tempfile
import unittest
from pathlib import Path

from PyQt6.QtCore import QSettings

from src.program_manager import ProgramManager
from src.registry_scanner import AdobeProgram


class ProgramManagerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
        QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, self._tmp.name)

        self.manager = ProgramManager()
        self.manager.settings = QSettings(str(Path(self._tmp.name) / "settings.ini"), QSettings.Format.IniFormat)
        self.manager.custom_categories = {}
        self.manager.hidden_programs = []
        self.manager.favorite_programs = []
        self.manager.pinned_recent_programs = []
        self.manager.programs = [
            AdobeProgram(
                name="Photoshop",
                display_name="Adobe Photoshop 2026",
                version="2026",
                install_path=r"C:\\Adobe\\Photoshop",
                executable_path=r"C:\\Adobe\\Photoshop\\Photoshop.exe",
                icon_path="",
                category="image",
            ),
            AdobeProgram(
                name="Premiere Pro",
                display_name="Adobe Premiere Pro 2026",
                version="2026",
                install_path=r"C:\\Adobe\\Premiere",
                executable_path=r"C:\\Adobe\\Premiere\\Adobe Premiere Pro.exe",
                icon_path="",
                category="video",
            ),
        ]

    def tearDown(self):
        self._tmp.cleanup()

    def test_initials_and_subsequence_search(self):
        results = self.manager.search_programs("app")
        self.assertTrue(any("Premiere" in p.display_name for p in results))

        results = self.manager.search_programs("ps")
        self.assertTrue(any("Photoshop" in p.display_name for p in results))

    def test_favorites_toggle(self):
        path = self.manager.programs[0].executable_path
        self.manager.add_favorite(path)
        self.assertTrue(self.manager.is_favorite(path))

        favs = self.manager.get_favorite_programs()
        self.assertEqual(len(favs), 1)
        self.assertIn("Photoshop", favs[0].display_name)

        self.manager.remove_favorite(path)
        self.assertFalse(self.manager.is_favorite(path))

    def test_custom_category_assignment(self):
        p = self.manager.programs[0]
        self.manager.set_program_category(p, "retouch")
        self.assertEqual(p.category, "retouch")
        self.assertIn(p.executable_path, self.manager.custom_categories["retouch"])


if __name__ == "__main__":
    unittest.main()
