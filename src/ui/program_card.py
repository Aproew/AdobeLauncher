"""Program card widget."""

from __future__ import annotations

import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction, QColor, QCursor, QFont, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QLabel,
    QMenu,
    QPushButton,
    QVBoxLayout,
)

from ..i18n import category_name, tr
from ..registry_scanner import AdobeProgram
from ..utils.icon_extractor import IconCache
from .styles import CARD_STYLE, CATEGORY_COLORS


class ProgramCard(QFrame):
    clicked = pyqtSignal(AdobeProgram)
    launch_requested = pyqtSignal(AdobeProgram)
    category_change_requested = pyqtSignal(AdobeProgram)
    hide_requested = pyqtSignal(AdobeProgram)
    favorite_toggle_requested = pyqtSignal(AdobeProgram)
    pin_recent_toggle_requested = pyqtSignal(AdobeProgram)

    def __init__(self, program: AdobeProgram, is_favorite: bool = False, is_pinned_recent: bool = False, parent=None):
        super().__init__(parent)
        self.program = program
        self.is_favorite = is_favorite
        self.is_pinned_recent = is_pinned_recent
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("programCard")
        self.setFixedSize(210, 230)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet(CARD_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(8)

        self.favorite_badge = QLabel("★" if self.is_favorite else "")
        self.favorite_badge.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.favorite_badge.setStyleSheet("color:#FFD166;font-size:16px;font-weight:bold;")
        layout.addWidget(self.favorite_badge)

        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFixedHeight(70)
        self._load_icon()
        layout.addWidget(self.icon_label)

        self.name_label = QLabel(self.program.display_name)
        self.name_label.setWordWrap(True)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-size:13px;font-weight:600;color:white;")
        layout.addWidget(self.name_label)

        version_text = f"v{self.program.version}" if self.program.version else ""
        self.version_label = QLabel(version_text)
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.version_label.setStyleSheet("font-size:11px;color:#A0A0A0;")
        layout.addWidget(self.version_label)

        self.category_label = QLabel(category_name(self.program.category))
        color = CATEGORY_COLORS.get(self.program.category, "#666666")
        self.category_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.category_label.setStyleSheet(
            f"background:{color}33;color:{color};border:1px solid {color}66;border-radius:4px;padding:2px 8px;font-size:10px;"
        )
        layout.addWidget(self.category_label)

        self.launch_btn = QPushButton(tr("launch"))
        self.launch_btn.setStyleSheet(
            f"QPushButton{{background:{color};color:white;border:none;border-radius:6px;padding:8px;font-weight:700;}}"
            f"QPushButton:hover{{background:{color}DD;}}"
        )
        self.launch_btn.clicked.connect(lambda: self.launch_requested.emit(self.program))
        layout.addWidget(self.launch_btn)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(Qt.GlobalColor.black)
        self.setGraphicsEffect(shadow)

    def _load_icon(self) -> None:
        if self.program.executable_path and os.path.exists(self.program.executable_path):
            icon = IconCache.get_icon(self.program.executable_path, 64)
            if icon:
                self.icon_label.setPixmap(icon.pixmap(64, 64))
                return
        self.icon_label.setPixmap(self._default_icon())

    def _default_icon(self) -> QPixmap:
        pixmap = QPixmap(64, 64)
        color = CATEGORY_COLORS.get(self.program.category, "#666666")
        pixmap.fill(QColor(color))
        painter = QPainter(pixmap)
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, (self.program.display_name or "A")[0].upper())
        painter.end()
        return pixmap

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.program)
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.pos())
        super().mousePressEvent(event)

    def _show_context_menu(self, pos) -> None:
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu{background:#2D2D2D;border:1px solid #444;border-radius:8px;}"
            "QMenu::item{padding:8px 20px;color:white;}"
            "QMenu::item:selected{background:#3D3D3D;}"
        )

        launch_action = QAction(tr("launch"), self)
        launch_action.triggered.connect(lambda: self.launch_requested.emit(self.program))
        menu.addAction(launch_action)

        open_dir_action = QAction(tr("open_install_folder"), self)
        open_dir_action.triggered.connect(self._open_install_dir)
        menu.addAction(open_dir_action)

        menu.addSeparator()

        fav_action = QAction(tr("remove_favorite") if self.is_favorite else tr("add_favorite"), self)
        fav_action.triggered.connect(lambda: self.favorite_toggle_requested.emit(self.program))
        menu.addAction(fav_action)

        pin_action = QAction(tr("unpin_recent") if self.is_pinned_recent else tr("pin_recent"), self)
        pin_action.triggered.connect(lambda: self.pin_recent_toggle_requested.emit(self.program))
        menu.addAction(pin_action)

        change_cat_action = QAction(tr("change_category_menu"), self)
        change_cat_action.triggered.connect(lambda: self.category_change_requested.emit(self.program))
        menu.addAction(change_cat_action)

        hide_action = QAction(tr("hide_program_menu"), self)
        hide_action.triggered.connect(lambda: self.hide_requested.emit(self.program))
        menu.addAction(hide_action)

        menu.exec(self.mapToGlobal(pos))

    def _open_install_dir(self) -> None:
        if self.program.install_path and os.path.exists(self.program.install_path):
            os.startfile(self.program.install_path)
        elif self.program.executable_path and os.path.exists(self.program.executable_path):
            os.startfile(os.path.dirname(self.program.executable_path))
