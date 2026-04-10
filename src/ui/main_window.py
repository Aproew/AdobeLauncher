"""
主窗口
Adobe Launcher的主界面
"""

import os
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QStackedWidget,
    QFrame, QDialog, QComboBox, QListWidget, QListWidgetItem,
    QMessageBox, QProgressDialog, QApplication
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QKeyEvent, QFont, QFontDatabase

from ..registry_scanner import AdobeProgram, RegistryScanner
from ..program_manager import ProgramManager, ScanThread, LoadCacheThread
from .styles import MAIN_STYLE, SEARCH_STYLE, SIDEBAR_STYLE, CATEGORY_COLORS
from .category_view import CategoryView, GridView
from .program_card import ProgramCard


class CategoryDialog(QDialog):
    """分类选择对话框"""
    
    def __init__(self, program: AdobeProgram, categories: dict, parent=None):
        super().__init__(parent)
        self.program = program
        self.categories = categories
        self.selected_category = None
        self._setup_ui()
    
    def _setup_ui(self):
        """设置UI"""
        self.setWindowTitle("更改分类")
        self.setFixedSize(350, 200)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: #1A1A1A;
                color: white;
            }}
            QLabel {{
                color: white;
                font-size: 14px;
            }}
            QComboBox {{
                background-color: #2D2D2D;
                color: white;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 8px;
                min-width: 200px;
            }}
            QComboBox:hover {{
                border-color: #505050;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
            QComboBox QAbstractItemView {{
                background-color: #2D2D2D;
                color: white;
                selection-background-color: #FF0000;
                border: 1px solid #404040;
            }}
            QPushButton {{
                background-color: #2D2D2D;
                color: white;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: #3D3D3D;
            }}
            QPushButton#primary {{
                background-color: #FF0000;
                border: none;
            }}
            QPushButton#primary:hover {{
                background-color: #CC0000;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 提示文本
        info = QLabel(f'为 "{self.program.display_name}" 选择分类：')
        layout.addWidget(info)
        
        # 分类下拉框
        self.combo = QComboBox()
        for cat_id, cat_name in self.categories.items():
            self.combo.addItem(cat_name, cat_id)
        
        # 设置当前分类
        current_index = self.combo.findData(self.program.category)
        if current_index >= 0:
            self.combo.setCurrentIndex(current_index)
        
        layout.addWidget(self.combo)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.setObjectName("primary")
        ok_btn.clicked.connect(self._on_ok)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
    
    def _on_ok(self):
        """确定按钮"""
        self.selected_category = self.combo.currentData()
        self.accept()


class SidebarButton(QPushButton):
    """侧边栏按钮"""
    
    def __init__(self, text: str, icon_text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(45)
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #B3B3B3;
                border: none;
                border-radius: 8px;
                padding: 10px 15px;
                text-align: left;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #3D3D3D;
                color: white;
            }
            QPushButton:checked {
                background-color: #FF0000;
                color: white;
                font-weight: bold;
            }
        """)


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.program_manager = ProgramManager()
        self.current_view = "all"  # all, recent, category
        self._setup_ui()
        self._apply_styles()
        self._load_programs()
    
    def _setup_ui(self):
        """设置UI"""
        self.setWindowTitle("Adobe Launcher")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 侧边栏
        self.sidebar = self._create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # 主内容区
        self.content_area = self._create_content_area()
        main_layout.addWidget(self.content_area, 1)
        
        # 状态栏
        self.statusBar().showMessage("就绪")
        self.statusBar().setStyleSheet("""
            QStatusBar {
                background-color: #1A1A1A;
                color: #888888;
                border-top: 1px solid #2D2D2D;
            }
        """)
    
    def _create_sidebar(self) -> QFrame:
        """创建侧边栏"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(SIDEBAR_STYLE)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(10)
        
        # Logo
        logo_layout = QHBoxLayout()
        logo_icon = QLabel("A")
        logo_icon.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #FF0000;
            background: transparent;
        """)
        logo_layout.addWidget(logo_icon)
        
        logo_text = QLabel("Adobe\nLauncher")
        logo_text.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: white;
            background: transparent;
        """)
        logo_layout.addWidget(logo_text)
        logo_layout.addStretch()
        
        layout.addLayout(logo_layout)
        layout.addSpacing(30)
        
        # 导航按钮
        self.nav_all = SidebarButton("全部程序", "🏠")
        self.nav_all.setChecked(True)
        self.nav_all.clicked.connect(lambda: self._switch_view("all"))
        layout.addWidget(self.nav_all)
        
        self.nav_recent = SidebarButton("最近使用", "🕐")
        self.nav_recent.clicked.connect(lambda: self._switch_view("recent"))
        layout.addWidget(self.nav_recent)
        
        layout.addSpacing(20)
        
        # 分类标题
        cat_title = QLabel("分类")
        cat_title.setStyleSheet("""
            color: #666666;
            font-size: 12px;
            font-weight: bold;
            padding-left: 10px;
            background: transparent;
        """)
        layout.addWidget(cat_title)
        
        # 分类按钮
        self.category_buttons = {}
        for cat_id, cat_name in RegistryScanner.CATEGORY_NAMES.items():
            btn = SidebarButton(cat_name)
            btn.clicked.connect(lambda checked, cid=cat_id: self._switch_category(cid))
            self.category_buttons[cat_id] = btn
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # 底部按钮
        self.refresh_btn = SidebarButton("刷新列表", "🔄")
        self.refresh_btn.clicked.connect(lambda: self._refresh_programs(force_scan=True))
        layout.addWidget(self.refresh_btn)
        
        return sidebar
    
    def _create_content_area(self) -> QWidget:
        """创建主内容区"""
        content = QWidget()
        content.setStyleSheet("background-color: #1A1A1A;")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # 顶部栏
        header = QHBoxLayout()
        
        # 标题
        self.page_title = QLabel("全部程序")
        self.page_title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: white;
            background: transparent;
        """)
        header.addWidget(self.page_title)
        
        header.addStretch()
        
        # 搜索框
        self.search_box = QLineEdit()
        self.search_box.setObjectName("searchBox")
        self.search_box.setPlaceholderText("搜索程序...")
        self.search_box.setFixedWidth(300)
        self.search_box.textChanged.connect(self._on_search)
        self.search_box.setStyleSheet(SEARCH_STYLE)
        header.addWidget(self.search_box)
        
        layout.addLayout(header)
        
        # 内容堆叠
        self.stack = QStackedWidget()
        
        # 分类视图
        self.category_view = CategoryView()
        self.category_view.program_clicked.connect(self._on_program_clicked)
        self.category_view.program_launch.connect(self._on_program_launch)
        self.category_view.program_category_change.connect(self._on_category_change)
        self.category_view.program_hide.connect(self._on_program_hide)
        self.stack.addWidget(self.category_view)
        
        # 搜索/最近使用视图
        self.grid_view = GridView()
        self.grid_view.program_clicked.connect(self._on_program_clicked)
        self.grid_view.program_launch.connect(self._on_program_launch)
        self.grid_view.program_category_change.connect(self._on_category_change)
        self.grid_view.program_hide.connect(self._on_program_hide)
        self.stack.addWidget(self.grid_view)
        
        layout.addWidget(self.stack)
        
        return content
    
    def _apply_styles(self):
        """应用样式"""
        self.setStyleSheet(MAIN_STYLE)
    
    def _load_programs(self):
        """加载程序（优先使用缓存）"""
        # 检查是否有缓存
        cached_programs = self.program_manager._load_cached_programs()
        
        if cached_programs:
            # 有缓存，快速加载
            self._on_programs_loaded(cached_programs, from_cache=True)
            
            # 在后台检查程序是否仍然有效（可选）
            # 这里可以添加后台验证逻辑
        else:
            # 无缓存，显示进度对话框并扫描
            self._start_scan()
    
    def _start_scan(self):
        """开始扫描"""
        # 显示进度对话框
        self.progress = QProgressDialog("正在扫描Adobe程序...", "取消", 0, 0, self)
        self.progress.setWindowTitle("请稍候")
        self.progress.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress.setCancelButton(None)
        self.progress.setMinimumDuration(0)
        self.progress.show()
        
        # 在后台线程扫描
        self.scan_thread = ScanThread(self.program_manager, use_cache=False)
        self.scan_thread.finished.connect(self._on_scan_finished)
        self.scan_thread.progress.connect(self._on_scan_progress)
        self.scan_thread.start()
    
    def _on_scan_progress(self, message: str):
        """扫描进度"""
        self.progress.setLabelText(message)
        self.statusBar().showMessage(message)
    
    def _on_scan_finished(self, programs):
        """扫描完成"""
        if hasattr(self, 'progress') and self.progress:
            self.progress.close()
        
        self._on_programs_loaded(programs, from_cache=False)
    
    def _on_programs_loaded(self, programs: list, from_cache: bool = False):
        """程序加载完成（无论是从缓存还是扫描）"""
        count = len(programs)
        
        if from_cache:
            self.statusBar().showMessage(f"已从缓存加载 {count} 个程序")
        else:
            self.statusBar().showMessage(f"已加载 {count} 个程序")
        
        # 更新视图
        categories = self.program_manager.get_all_categories()
        self.category_view.set_programs(programs, categories)
        
        # 更新标题
        self.page_title.setText(f"全部程序 ({count})")
    
    def _switch_view(self, view: str):
        """切换视图"""
        self.current_view = view
        
        # 更新按钮状态
        self.nav_all.setChecked(view == "all")
        self.nav_recent.setChecked(view == "recent")
        for btn in self.category_buttons.values():
            btn.setChecked(False)
        
        if view == "all":
            self.stack.setCurrentIndex(0)
            self.page_title.setText(f"全部程序 ({len(self.program_manager.programs)})")
            self.search_box.clear()
        elif view == "recent":
            self._show_recent_programs()
    
    def _switch_category(self, category: str):
        """切换分类"""
        self.current_view = f"category_{category}"
        
        # 更新按钮状态
        self.nav_all.setChecked(False)
        self.nav_recent.setChecked(False)
        for cid, btn in self.category_buttons.items():
            btn.setChecked(cid == category)
        
        # 显示该分类的程序
        programs = self.program_manager.get_programs_by_category(category)
        cat_name = RegistryScanner.CATEGORY_NAMES.get(category, category)
        
        self.grid_view.set_programs(programs, f"{cat_name} ({len(programs)})")
        self.stack.setCurrentIndex(1)
    
    def _show_recent_programs(self):
        """显示最近使用的程序"""
        recent = self.program_manager.get_recent_programs()
        
        if not recent:
            self.grid_view.set_programs([], "最近使用 (无)")
        else:
            # 获取程序对象
            programs = []
            for item in recent:
                program = self.program_manager.get_program_by_path(item.get("path", ""))
                if program:
                    programs.append(program)
            
            self.grid_view.set_programs(programs, f"最近使用 ({len(programs)})")
        
        self.stack.setCurrentIndex(1)
        self.page_title.setText("最近使用")
    
    def _on_search(self, text: str):
        """搜索"""
        if not text:
            if self.current_view == "all":
                self.stack.setCurrentIndex(0)
                self.page_title.setText(f"全部程序 ({len(self.program_manager.programs)})")
            return
        
        # 搜索程序
        results = self.program_manager.search_programs(text)
        self.grid_view.set_programs(results, f'搜索结果: "{text}" ({len(results)})')
        self.stack.setCurrentIndex(1)
    
    def _on_program_clicked(self, program: AdobeProgram):
        """程序卡片点击"""
        # 可以显示详细信息
        pass
    
    def _on_program_launch(self, program: AdobeProgram):
        """启动程序"""
        if self.program_manager.launch_program(program):
            self.statusBar().showMessage(f"已启动: {program.display_name}", 3000)
            
            # 如果正在查看最近使用，刷新视图
            if self.current_view == "recent":
                QTimer.singleShot(500, self._show_recent_programs)
        else:
            QMessageBox.warning(self, "启动失败", f"无法启动: {program.display_name}\n请检查程序是否已安装。")
    
    def _on_category_change(self, program: AdobeProgram):
        """更改分类"""
        categories = self.program_manager.get_all_categories()
        
        dialog = CategoryDialog(program, categories, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_category = dialog.selected_category
            if new_category and new_category != program.category:
                self.program_manager.set_program_category(program, new_category)
                self._refresh_programs()
                self.statusBar().showMessage(f"已更改分类: {program.display_name}", 3000)
    
    def _on_program_hide(self, program: AdobeProgram):
        """隐藏程序"""
        reply = QMessageBox.question(
            self, "确认隐藏",
            f'确定要隐藏 "{program.display_name}" 吗？\n可以在设置中恢复显示。',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.program_manager.hide_program(program)
            self._refresh_programs()
            self.statusBar().showMessage(f"已隐藏: {program.display_name}", 3000)
    
    def _refresh_programs(self, force_scan: bool = False):
        """刷新程序列表
        
        Args:
            force_scan: 是否强制重新扫描，默认为False（优先使用缓存）
        """
        if force_scan:
            # 强制重新扫描
            self._start_scan()
        else:
            # 优先使用缓存
            self._load_programs()
    
    def keyPressEvent(self, event: QKeyEvent):
        """键盘事件"""
        if event.key() == Qt.Key.Key_F5:
            # F5 强制重新扫描
            self._refresh_programs(force_scan=True)
        elif event.key() == Qt.Key.Key_Escape:
            if self.search_box.hasFocus():
                self.search_box.clear()
                self.search_box.clearFocus()
            else:
                self._switch_view("all")
        else:
            super().keyPressEvent(event)