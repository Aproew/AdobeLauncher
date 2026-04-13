"""Category/grid views."""

from __future__ import annotations

from typing import Dict, List, Set

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..registry_scanner import AdobeProgram
from .program_card import ProgramCard
from .styles import CATEGORY_COLORS


class CategorySection(QFrame):
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    program_favorite_toggle = pyqtSignal(AdobeProgram)
    program_pin_recent_toggle = pyqtSignal(AdobeProgram)

    def __init__(self, category_id: str, category_name: str, favorite_paths: Set[str], pinned_paths: Set[str], parent=None):
        super().__init__(parent)
        self.category_id = category_id
        self.category_name = category_name
        self.favorite_paths = favorite_paths
        self.pinned_paths = pinned_paths
        self.cards: List[ProgramCard] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        header = QHBoxLayout()
        color = CATEGORY_COLORS.get(self.category_id, "#666666")

        self.title = QLabel(self.category_name)
        self.title.setStyleSheet(f"font-size:18px;font-weight:700;color:{color};")
        header.addWidget(self.title)

        self.count_label = QLabel("0")
        self.count_label.setStyleSheet("font-size:12px;color:#9A9A9A;")
        header.addWidget(self.count_label)
        header.addStretch()

        layout.addLayout(header)

        self.row = QHBoxLayout()
        self.row.setSpacing(14)
        self.row.setAlignment(Qt.AlignmentFlag.AlignLeft)

        container = QWidget()
        container.setLayout(self.row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(container)
        scroll.setFixedHeight(280)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        layout.addWidget(scroll)

    def add_program(self, program: AdobeProgram) -> None:
        card = ProgramCard(
            program,
            is_favorite=program.executable_path in self.favorite_paths,
            is_pinned_recent=program.executable_path in self.pinned_paths,
        )
        card.clicked.connect(self.program_clicked.emit)
        card.launch_requested.connect(self.program_launch.emit)
        card.category_change_requested.connect(self.program_category_change.emit)
        card.hide_requested.connect(self.program_hide.emit)
        card.favorite_toggle_requested.connect(self.program_favorite_toggle.emit)
        card.pin_recent_toggle_requested.connect(self.program_pin_recent_toggle.emit)
        self.cards.append(card)
        self.row.addWidget(card)
        self.count_label.setText(str(len(self.cards)))


class CategoryView(QWidget):
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    program_favorite_toggle = pyqtSignal(AdobeProgram)
    program_pin_recent_toggle = pyqtSignal(AdobeProgram)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sections: Dict[str, CategorySection] = {}
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")

        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setSpacing(16)

        self.scroll.setWidget(self.content)
        layout.addWidget(self.scroll)

    def set_programs(
        self,
        programs: List[AdobeProgram],
        categories: Dict[str, str],
        favorite_paths: Set[str],
        pinned_paths: Set[str],
    ) -> None:
        self._clear_sections()

        grouped: Dict[str, List[AdobeProgram]] = {}
        for p in programs:
            grouped.setdefault(p.category, []).append(p)

        order = ["image", "video", "audio", "design", "uiux", "3d", "document", "animation", "web", "development", "other"]
        for cat in order + [c for c in grouped.keys() if c not in order]:
            items = grouped.get(cat) or []
            if not items:
                continue
            section = CategorySection(cat, categories.get(cat, cat), favorite_paths, pinned_paths)
            section.program_clicked.connect(self.program_clicked.emit)
            section.program_launch.connect(self.program_launch.emit)
            section.program_category_change.connect(self.program_category_change.emit)
            section.program_hide.connect(self.program_hide.emit)
            section.program_favorite_toggle.connect(self.program_favorite_toggle.emit)
            section.program_pin_recent_toggle.connect(self.program_pin_recent_toggle.emit)
            for program in items:
                section.add_program(program)
            self.sections[cat] = section
            self.content_layout.addWidget(section)

    def _clear_sections(self) -> None:
        for section in self.sections.values():
            section.deleteLater()
        self.sections.clear()


class GridView(QWidget):
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    program_favorite_toggle = pyqtSignal(AdobeProgram)
    program_pin_recent_toggle = pyqtSignal(AdobeProgram)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cards: List[ProgramCard] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        self.title = QLabel("Programs")
        self.title.setStyleSheet("font-size:20px;font-weight:700;color:white;")
        layout.addWidget(self.title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")

        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setSpacing(18)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.grid_host)
        layout.addWidget(scroll)

    def set_programs(
        self,
        programs: List[AdobeProgram],
        title: str,
        favorite_paths: Set[str],
        pinned_paths: Set[str],
    ) -> None:
        self.title.setText(title)
        for card in self.cards:
            card.deleteLater()
        self.cards.clear()

        columns = 4
        for index, program in enumerate(programs):
            card = ProgramCard(
                program,
                is_favorite=program.executable_path in favorite_paths,
                is_pinned_recent=program.executable_path in pinned_paths,
            )
            card.clicked.connect(self.program_clicked.emit)
            card.launch_requested.connect(self.program_launch.emit)
            card.category_change_requested.connect(self.program_category_change.emit)
            card.hide_requested.connect(self.program_hide.emit)
            card.favorite_toggle_requested.connect(self.program_favorite_toggle.emit)
            card.pin_recent_toggle_requested.connect(self.program_pin_recent_toggle.emit)
            self.cards.append(card)

            row = index // columns
            col = index % columns
            self.grid.addWidget(card, row, col)
