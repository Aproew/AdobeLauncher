"""Main window UI."""

from __future__ import annotations

import logging
from typing import Dict, List, Set

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressDialog,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..i18n import category_name, get_language, language_display_options, set_language, tr
from ..logging_utils import setup_logging
from ..program_manager import ProgramManager, ScanThread
from ..registry_scanner import AdobeProgram, RegistryScanner
from .category_view import CategoryView, GridView
from .styles import MAIN_STYLE, SEARCH_STYLE, SIDEBAR_STYLE

logger = logging.getLogger(__name__)


class SidebarButton(QPushButton):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(42)
        self.setStyleSheet(
            "QPushButton{background:transparent;color:#B3B3B3;border:none;border-radius:8px;padding:10px 14px;text-align:left;}"
            "QPushButton:hover{background:#3D3D3D;color:white;}"
            "QPushButton:checked{background:#FF0000;color:white;font-weight:700;}"
        )


class CategoryDialog(QDialog):
    def __init__(self, program: AdobeProgram, categories: Dict[str, str], parent=None):
        super().__init__(parent)
        self.selected_category: str | None = None
        self._program = program
        self._categories = categories
        self._build()

    def _build(self) -> None:
        self.setWindowTitle(tr("change_category"))
        self.setFixedSize(360, 180)
        self.setStyleSheet("QDialog{background:#1A1A1A;color:white;}QLabel{color:white;}QComboBox{background:#2D2D2D;color:white;border:1px solid #444;border-radius:6px;padding:8px;}QPushButton{background:#2D2D2D;color:white;border:1px solid #444;border-radius:6px;padding:8px 16px;}QPushButton#primary{background:#FF0000;border:none;}")

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("select_category_for", name=self._program.display_name)))

        self.combo = QComboBox()
        for cat_id, cat_name in self._categories.items():
            self.combo.addItem(cat_name, cat_id)

        idx = self.combo.findData(self._program.category)
        if idx >= 0:
            self.combo.setCurrentIndex(idx)
        layout.addWidget(self.combo)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel = QPushButton(tr("cancel"))
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)

        ok = QPushButton(tr("save"))
        ok.setObjectName("primary")
        ok.clicked.connect(self._save)
        buttons.addWidget(ok)

        layout.addLayout(buttons)

    def _save(self) -> None:
        self.selected_category = self.combo.currentData()
        self.accept()


class SettingsDialog(QDialog):
    language_applied = pyqtSignal()

    def __init__(self, manager: ProgramManager, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.language_changed = False
        self._previous_lang = get_language()
        self._build()

    def _build(self) -> None:
        self.setWindowTitle(tr("settings_title"))
        self.setFixedSize(540, 470)
        self.setStyleSheet("QDialog{background:#1A1A1A;color:white;}QLabel{color:white;}QListWidget{background:#222;border:1px solid #3C3C3C;color:white;}QPushButton{background:#2D2D2D;color:white;border:1px solid #444;border-radius:6px;padding:8px 14px;}QPushButton#primary{background:#FF0000;border:none;}")

        layout = QVBoxLayout(self)

        self.language_label = QLabel(tr("language"))
        layout.addWidget(self.language_label)
        lang_row = QHBoxLayout()
        self.language_combo = QComboBox()
        options = language_display_options()
        for code, label in options.items():
            self.language_combo.addItem(label, code)
        idx = self.language_combo.findData(get_language())
        if idx >= 0:
            self.language_combo.setCurrentIndex(idx)
        lang_row.addWidget(self.language_combo)

        self.apply_btn = QPushButton(tr("apply"))
        self.apply_btn.setObjectName("primary")
        self.apply_btn.clicked.connect(self._apply_language)
        lang_row.addWidget(self.apply_btn)
        layout.addLayout(lang_row)

        layout.addSpacing(10)
        self.maintenance_label = QLabel(tr("maintenance"))
        layout.addWidget(self.maintenance_label)
        row = QHBoxLayout()

        self.clear_cache_btn = QPushButton(tr("clear_cache"))
        self.clear_cache_btn.clicked.connect(self.manager.clear_cache)
        row.addWidget(self.clear_cache_btn)

        self.clear_recent_btn = QPushButton(tr("clear_recent"))
        self.clear_recent_btn.clicked.connect(self.manager.clear_recent_programs)
        row.addWidget(self.clear_recent_btn)

        self.open_logs_btn = QPushButton(tr("open_logs"))
        self.open_logs_btn.clicked.connect(self._open_logs)
        row.addWidget(self.open_logs_btn)

        layout.addLayout(row)
        layout.addSpacing(10)

        self.hidden_programs_label = QLabel(tr("hidden_programs"))
        layout.addWidget(self.hidden_programs_label)
        self.hidden_list = QListWidget()
        for path in self.manager.get_hidden_programs():
            self.hidden_list.addItem(QListWidgetItem(path))
        layout.addWidget(self.hidden_list, 1)

        bottom = QHBoxLayout()
        self.restore_btn = QPushButton(tr("restore_selected"))
        self.restore_btn.setObjectName("primary")
        self.restore_btn.clicked.connect(self._restore_selected)
        bottom.addWidget(self.restore_btn)

        self.close_btn = QPushButton(tr("close"))
        self.close_btn.clicked.connect(self._save_and_close)
        bottom.addWidget(self.close_btn)
        bottom.addStretch()
        layout.addLayout(bottom)

    def _apply_language(self) -> None:
        new_lang = str(self.language_combo.currentData())
        applied = set_language(new_lang)
        changed_now = applied != self._previous_lang
        self.language_changed = self.language_changed or changed_now
        self._previous_lang = applied
        if changed_now:
            self._retranslate_dialog()
            self.language_applied.emit()

    def _retranslate_dialog(self) -> None:
        self.setWindowTitle(tr("settings_title"))
        self.language_label.setText(tr("language"))
        self.apply_btn.setText(tr("apply"))
        self.maintenance_label.setText(tr("maintenance"))
        self.clear_cache_btn.setText(tr("clear_cache"))
        self.clear_recent_btn.setText(tr("clear_recent"))
        self.open_logs_btn.setText(tr("open_logs"))
        self.hidden_programs_label.setText(tr("hidden_programs"))
        self.restore_btn.setText(tr("restore_selected"))
        self.close_btn.setText(tr("close"))

    def _save_and_close(self) -> None:
        self._apply_language()
        self.accept()

    def _open_logs(self) -> None:
        log_file = setup_logging()
        log_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            import os

            os.startfile(str(log_file.parent))
        except Exception:
            logger.exception("Failed to open log directory")

    def _restore_selected(self) -> None:
        current = self.hidden_list.currentItem()
        if not current:
            return
        path = current.text()
        self.manager.unhide_path(path)
        row = self.hidden_list.row(current)
        self.hidden_list.takeItem(row)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.program_manager = ProgramManager()
        self.current_view = "all"
        self.current_category = ""

        self._setup_ui()
        self.setStyleSheet(MAIN_STYLE)
        self._refresh_programs(force_scan=False)

    def _setup_ui(self) -> None:
        self.setWindowTitle(tr("app_title"))
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._create_sidebar())
        root.addWidget(self._create_content(), 1)

        self.statusBar().setStyleSheet("QStatusBar{background:#1A1A1A;color:#8A8A8A;border-top:1px solid #2D2D2D;}")
        self.statusBar().showMessage(tr("ready"))

    def _create_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(SIDEBAR_STYLE)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 18, 14, 18)

        self.logo = QLabel(tr("app_title"))
        self.logo.setStyleSheet("font-size:20px;font-weight:700;color:white;padding:8px;")
        layout.addWidget(self.logo)
        layout.addSpacing(10)

        self.nav_all = SidebarButton(tr("all_programs"))
        self.nav_all.setChecked(True)
        self.nav_all.clicked.connect(lambda: self._switch_view("all"))
        layout.addWidget(self.nav_all)

        self.nav_favorites = SidebarButton(tr("favorites"))
        self.nav_favorites.clicked.connect(lambda: self._switch_view("favorites"))
        layout.addWidget(self.nav_favorites)

        self.nav_recent = SidebarButton(tr("recent"))
        self.nav_recent.clicked.connect(lambda: self._switch_view("recent"))
        layout.addWidget(self.nav_recent)

        layout.addSpacing(8)
        self.categories_title = QLabel(tr("categories"))
        self.categories_title.setStyleSheet("color:#7A7A7A;font-size:12px;font-weight:700;padding-left:10px;")
        layout.addWidget(self.categories_title)

        self.category_buttons: Dict[str, SidebarButton] = {}
        for cat_id in RegistryScanner.CATEGORY_NAMES.keys():
            btn = SidebarButton(category_name(cat_id))
            btn.clicked.connect(lambda _, cid=cat_id: self._switch_category(cid))
            self.category_buttons[cat_id] = btn
            layout.addWidget(btn)

        layout.addStretch()

        self.settings_btn = SidebarButton(tr("settings"))
        self.settings_btn.clicked.connect(self._open_settings)
        self.settings_btn.setCheckable(False)
        layout.addWidget(self.settings_btn)

        self.refresh_btn = SidebarButton(tr("refresh"))
        self.refresh_btn.clicked.connect(lambda: self._refresh_programs(force_scan=True))
        self.refresh_btn.setCheckable(False)
        layout.addWidget(self.refresh_btn)

        return sidebar

    def _create_content(self) -> QWidget:
        content = QWidget()
        content.setStyleSheet("background:#1A1A1A;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(16)

        header = QHBoxLayout()
        self.page_title = QLabel(tr("all_programs"))
        self.page_title.setStyleSheet("font-size:28px;font-weight:700;color:white;")
        header.addWidget(self.page_title)

        header.addStretch()

        self.search_box = QLineEdit()
        self.search_box.setObjectName("searchBox")
        self.search_box.setPlaceholderText(tr("search_placeholder"))
        self.search_box.setFixedWidth(340)
        self.search_box.setStyleSheet(SEARCH_STYLE)
        self.search_box.textChanged.connect(self._on_search)
        header.addWidget(self.search_box)

        layout.addLayout(header)

        self.stack = QStackedWidget()
        self.category_view = CategoryView()
        self.grid_view = GridView()

        self._connect_program_signals(self.category_view)
        self._connect_program_signals(self.grid_view)

        self.stack.addWidget(self.category_view)
        self.stack.addWidget(self.grid_view)

        layout.addWidget(self.stack, 1)
        return content

    def _connect_program_signals(self, widget) -> None:
        widget.program_launch.connect(self._on_program_launch)
        widget.program_category_change.connect(self._on_category_change)
        widget.program_hide.connect(self._on_program_hide)
        widget.program_favorite_toggle.connect(self._on_program_favorite_toggle)
        widget.program_pin_recent_toggle.connect(self._on_program_pin_recent_toggle)

    def _favorite_paths(self) -> Set[str]:
        return set(self.program_manager.favorite_programs)

    def _pinned_paths(self) -> Set[str]:
        return set(self.program_manager.pinned_recent_programs)

    def _refresh_programs(self, force_scan: bool) -> None:
        self.progress = QProgressDialog("Scanning Adobe programs...", "", 0, 0, self)
        self.progress.setWindowTitle("Please wait")
        self.progress.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress.setCancelButton(None)
        self.progress.setMinimumDuration(0)
        self.progress.show()

        self.scan_thread = ScanThread(self.program_manager, use_cache=not force_scan)
        self.scan_thread.progress.connect(lambda msg: self.statusBar().showMessage(msg))
        self.scan_thread.finished.connect(self._on_scan_finished)
        self.scan_thread.start()

    def _on_scan_finished(self, programs: List[AdobeProgram]) -> None:
        if self.progress:
            self.progress.close()

        if self.scan_thread.use_cache and self.program_manager._is_cache_valid():
            self.program_manager.set_programs(programs)
        else:
            self.program_manager.set_programs(programs)
            self.program_manager._save_cached_programs(programs)

        self.statusBar().showMessage(tr("loaded_count", count=len(self.program_manager.programs)))
        self._update_views_after_data_change()

    def _update_views_after_data_change(self) -> None:
        categories = self.program_manager.get_all_categories()
        localized_categories = {cat_id: category_name(cat_id) if cat_id in RegistryScanner.CATEGORY_NAMES else cat_name for cat_id, cat_name in categories.items()}

        self.category_view.set_programs(
            self.program_manager.programs,
            localized_categories,
            self._favorite_paths(),
            self._pinned_paths(),
        )

        if self.current_view == "all":
            self._switch_view("all")
        elif self.current_view == "favorites":
            self._switch_view("favorites")
        elif self.current_view == "recent":
            self._switch_view("recent")
        elif self.current_view == "category":
            self._switch_category(self.current_category)

    def _switch_view(self, view: str) -> None:
        self.current_view = view
        self.nav_all.setChecked(view == "all")
        self.nav_favorites.setChecked(view == "favorites")
        self.nav_recent.setChecked(view == "recent")
        for btn in self.category_buttons.values():
            btn.setChecked(False)

        if view == "all":
            self.stack.setCurrentIndex(0)
            self.page_title.setText(f"{tr('all_programs')} ({len(self.program_manager.programs)})")
            return

        if view == "favorites":
            programs = self.program_manager.get_favorite_programs()
            self.grid_view.set_programs(programs, f"{tr('favorites')} ({len(programs)})", self._favorite_paths(), self._pinned_paths())
            self.stack.setCurrentIndex(1)
            self.page_title.setText(tr("favorites"))
            return

        if view == "recent":
            self._show_recent_programs()
            return

    def _switch_category(self, category: str) -> None:
        self.current_view = "category"
        self.current_category = category

        self.nav_all.setChecked(False)
        self.nav_favorites.setChecked(False)
        self.nav_recent.setChecked(False)
        for cat_id, btn in self.category_buttons.items():
            btn.setChecked(cat_id == category)

        programs = self.program_manager.get_programs_by_category(category)
        name = category_name(category)
        self.grid_view.set_programs(programs, f"{name} ({len(programs)})", self._favorite_paths(), self._pinned_paths())
        self.stack.setCurrentIndex(1)
        self.page_title.setText(str(name))

    def _show_recent_programs(self) -> None:
        recent = self.program_manager.get_recent_programs()
        programs: List[AdobeProgram] = []
        for item in recent:
            p = self.program_manager.get_program_by_path(item.get("path", ""))
            if p:
                programs.append(p)

        self.grid_view.set_programs(programs, f"{tr('recent')} ({len(programs)})", self._favorite_paths(), self._pinned_paths())
        self.stack.setCurrentIndex(1)
        self.page_title.setText(tr("recent"))

    def _on_search(self, text: str) -> None:
        q = text.strip()
        if not q:
            self._switch_view(self.current_view if self.current_view in {"all", "favorites", "recent"} else "all")
            if self.current_view == "category" and self.current_category:
                self._switch_category(self.current_category)
            return

        results = self.program_manager.search_programs(q)
        self.grid_view.set_programs(results, tr("search_result", query=q, count=len(results)), self._favorite_paths(), self._pinned_paths())
        self.stack.setCurrentIndex(1)
        self.page_title.setText(tr("search"))

    def _on_program_launch(self, program: AdobeProgram) -> None:
        if self.program_manager.launch_program(program):
            self.statusBar().showMessage(f"{tr('launch')} {program.display_name}", 2500)
            if self.current_view == "recent":
                QTimer.singleShot(250, self._show_recent_programs)
        else:
            QMessageBox.warning(self, tr("launch_failed"), tr("launch_failed_msg", name=program.display_name))

    def _on_category_change(self, program: AdobeProgram) -> None:
        categories = self.program_manager.get_all_categories()
        localized = {cat_id: category_name(cat_id) if cat_id in RegistryScanner.CATEGORY_NAMES else cat_name for cat_id, cat_name in categories.items()}

        dialog = CategoryDialog(program, localized, self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.selected_category:
            self.program_manager.set_program_category(program, dialog.selected_category)
            self._update_views_after_data_change()
            self.statusBar().showMessage(f"{tr('change_category')} {program.display_name}", 2000)

    def _on_program_hide(self, program: AdobeProgram) -> None:
        reply = QMessageBox.question(
            self,
            tr("hide_program"),
            tr("hide_program_confirm", name=program.display_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.program_manager.hide_program(program)
            self.program_manager.programs = [p for p in self.program_manager.programs if p.executable_path != program.executable_path]
            self._update_views_after_data_change()

    def _on_program_favorite_toggle(self, program: AdobeProgram) -> None:
        path = program.executable_path
        if self.program_manager.is_favorite(path):
            self.program_manager.remove_favorite(path)
            self.statusBar().showMessage(tr("removed_favorite", name=program.display_name), 2000)
        else:
            self.program_manager.add_favorite(path)
            self.statusBar().showMessage(tr("added_favorite", name=program.display_name), 2000)
        self._update_views_after_data_change()

    def _on_program_pin_recent_toggle(self, program: AdobeProgram) -> None:
        path = program.executable_path
        if path in self.program_manager.pinned_recent_programs:
            self.program_manager.unpin_recent_program(path)
            self.statusBar().showMessage(tr("unpinned_recent_msg", name=program.display_name), 2000)
        else:
            self.program_manager.pin_recent_program(path)
            self.statusBar().showMessage(tr("pinned_recent_msg", name=program.display_name), 2000)
        self._show_recent_programs()

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self.program_manager, self)
        dialog.language_applied.connect(self._on_language_applied)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            if dialog.language_changed:
                self._retranslate_ui()
            self._update_views_after_data_change()

    def _on_language_applied(self) -> None:
        self._retranslate_ui()
        self._update_views_after_data_change()

    def _retranslate_ui(self) -> None:
        self.setWindowTitle(tr("app_title"))
        self.logo.setText(tr("app_title"))
        self.nav_all.setText(tr("all_programs"))
        self.nav_favorites.setText(tr("favorites"))
        self.nav_recent.setText(tr("recent"))
        self.categories_title.setText(tr("categories"))
        self.settings_btn.setText(tr("settings"))
        self.refresh_btn.setText(tr("refresh"))
        self.search_box.setPlaceholderText(tr("search_placeholder"))

        for cat_id, btn in self.category_buttons.items():
            btn.setText(category_name(cat_id))

        # Refresh visible titles/content texts.
        if self.current_view == "all":
            self.page_title.setText(f"{tr('all_programs')} ({len(self.program_manager.programs)})")
        elif self.current_view == "favorites":
            self.page_title.setText(tr("favorites"))
        elif self.current_view == "recent":
            self.page_title.setText(tr("recent"))
        elif self.current_view == "category" and self.current_category:
            self.page_title.setText(category_name(self.current_category))

        self.statusBar().showMessage(tr("ready"), 1500)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_F5:
            self._refresh_programs(force_scan=True)
            return
        if event.key() == Qt.Key.Key_Escape and self.search_box.hasFocus():
            self.search_box.clear()
            self.search_box.clearFocus()
            return
        super().keyPressEvent(event)
