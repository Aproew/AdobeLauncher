"""Adobe Launcher application entrypoint."""

from __future__ import annotations

import logging
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QFontDatabase
from PyQt6.QtWidgets import QApplication

from .logging_utils import setup_logging
from .ui.main_window import MainWindow

logger = logging.getLogger(__name__)


class AdobeLauncherApp:
    def __init__(self) -> None:
        self.app: QApplication | None = None
        self.window: MainWindow | None = None

    def run(self) -> int:
        setup_logging()

        if hasattr(Qt.ApplicationAttribute, "AA_EnableHighDpiScaling"):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
        if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps"):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Adobe Launcher")
        self.app.setApplicationVersion("1.1.0")
        self.app.setOrganizationName("AdobeLauncher")

        self._setup_fonts()

        self.window = MainWindow()
        self.window.show()
        logger.info("Application started")

        return self.app.exec()

    def _setup_fonts(self) -> None:
        assert self.app is not None
        try:
            families = set(QFontDatabase.families())
            if "Segoe UI" in families:
                font = QFont("Segoe UI", 10)
            elif "Microsoft YaHei" in families:
                font = QFont("Microsoft YaHei", 10)
            else:
                font = QFont("Arial", 10)
        except Exception:
            font = QFont("Arial", 10)

        self.app.setFont(font)


def main() -> None:
    app = AdobeLauncherApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
