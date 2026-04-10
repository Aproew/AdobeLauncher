"""
程序卡片组件
显示单个Adobe程序的信息和操作
"""

import os
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGraphicsDropShadowEffect, QMenu
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal, QTimer
from PyQt6.QtGui import QCursor, QAction

from ..registry_scanner import AdobeProgram
from ..utils.icon_extractor import IconCache
from .styles import CARD_STYLE, get_category_style, CATEGORY_COLORS


class ProgramCard(QFrame):
    """程序卡片"""
    
    # 信号
    clicked = pyqtSignal(AdobeProgram)
    launch_requested = pyqtSignal(AdobeProgram)
    category_change_requested = pyqtSignal(AdobeProgram)
    hide_requested = pyqtSignal(AdobeProgram)
    
    def __init__(self, program: AdobeProgram, parent=None):
        super().__init__(parent)
        self.program = program
        self.is_hovered = False
        self._setup_ui()
        self._setup_animations()
        self._apply_styles()
    
    def _setup_ui(self):
        """设置UI"""
        self.setObjectName("programCard")
        self.setFixedSize(200, 220)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 图标区域
        icon_container = QFrame()
        icon_container.setFixedSize(80, 80)
        icon_container.setStyleSheet("background: transparent; border: none;")
        
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(64, 64)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("background: transparent;")
        
        # 加载图标
        self._load_icon()
        
        icon_layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(icon_container, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 程序名称
        self.name_label = QLabel(self.program.display_name)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: white;
            background: transparent;
        """)
        layout.addWidget(self.name_label)
        
        # 版本号
        self.version_label = QLabel(f"v{self.program.version}" if self.program.version else "")
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.version_label.setStyleSheet("""
            font-size: 11px;
            color: #888888;
            background: transparent;
        """)
        layout.addWidget(self.version_label)
        
        # 类别标签
        self.category_label = QLabel(self._get_category_name())
        self.category_label.setObjectName("categoryLabel")
        self.category_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.category_label.setStyleSheet(self._get_category_style())
        layout.addWidget(self.category_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 启动按钮
        self.launch_btn = QPushButton("启动")
        self.launch_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.launch_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {CATEGORY_COLORS.get(self.program.category, '#666666')};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {CATEGORY_COLORS.get(self.program.category, '#666666')}DD;
            }}
        """)
        self.launch_btn.clicked.connect(self._on_launch_clicked)
        layout.addWidget(self.launch_btn)
        
        # 阴影效果
        self._setup_shadow()
    
    def _load_icon(self):
        """加载程序图标"""
        if self.program.executable_path and os.path.exists(self.program.executable_path):
            icon = IconCache.get_icon(self.program.executable_path, 64)
            if icon:
                pixmap = icon.pixmap(64, 64)
                self.icon_label.setPixmap(pixmap)
            else:
                self._set_default_icon()
        else:
            self._set_default_icon()
    
    def _set_default_icon(self):
        """设置默认图标"""
        # 使用程序名称首字母作为默认图标
        from PyQt6.QtGui import QPixmap, QPainter, QFont, QColor
        
        pixmap = QPixmap(64, 64)
        color = CATEGORY_COLORS.get(self.program.category, "#666666")
        pixmap.fill(QColor(color))
        
        painter = QPainter(pixmap)
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        
        # 获取首字母
        text = self.program.display_name[0].upper() if self.program.display_name else "A"
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, text)
        painter.end()
        
        self.icon_label.setPixmap(pixmap)
    
    def _setup_shadow(self):
        """设置阴影效果"""
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(20)
        self.shadow.setColor(Qt.GlobalColor.black)
        self.shadow.setOffset(0, 4)
        self.setGraphicsEffect(self.shadow)
    
    def _setup_animations(self):
        """设置动画"""
        # 悬停动画
        self.hover_animation = QPropertyAnimation(self, b"geometry")
        self.hover_animation.setDuration(150)
        self.hover_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # 阴影动画
        self.shadow_animation = QPropertyAnimation(self.shadow, b"blurRadius")
        self.shadow_animation.setDuration(150)
    
    def _apply_styles(self):
        """应用样式"""
        self.setStyleSheet(CARD_STYLE)
    
    def _get_category_name(self) -> str:
        """获取类别显示名称"""
        from ..registry_scanner import RegistryScanner
        categories = RegistryScanner.CATEGORY_NAMES
        return categories.get(self.program.category, "其他")
    
    def _get_category_style(self) -> str:
        """获取类别样式"""
        color = CATEGORY_COLORS.get(self.program.category, "#666666")
        return f"""
            background-color: {color}30;
            color: {color};
            border: 1px solid {color}60;
            border-radius: 4px;
            padding: 3px 10px;
            font-size: 10px;
            font-weight: bold;
        """
    
    def _on_launch_clicked(self):
        """启动按钮点击"""
        self.launch_requested.emit(self.program)
    
    def enterEvent(self, event):
        """鼠标进入"""
        self.is_hovered = True
        
        # 上浮效果
        geo = self.geometry()
        self.hover_animation.setStartValue(geo)
        self.hover_animation.setEndValue(geo.adjusted(0, -5, 0, -5))
        self.hover_animation.start()
        
        # 阴影增强
        self.shadow_animation.setStartValue(20)
        self.shadow_animation.setEndValue(30)
        self.shadow_animation.start()
        
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开"""
        self.is_hovered = False
        
        # 恢复位置
        geo = self.geometry()
        self.hover_animation.setStartValue(geo)
        self.hover_animation.setEndValue(geo.adjusted(0, 5, 0, 5))
        self.hover_animation.start()
        
        # 阴影恢复
        self.shadow_animation.setStartValue(30)
        self.shadow_animation.setEndValue(20)
        self.shadow_animation.start()
        
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.program)
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.pos())
        super().mousePressEvent(event)
    
    def _show_context_menu(self, pos):
        """显示右键菜单"""
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: #2D2D2D;
                border: 1px solid #404040;
                border-radius: 8px;
                padding: 5px;
            }}
            QMenu::item {{
                padding: 8px 25px;
                color: white;
                border-radius: 6px;
            }}
            QMenu::item:hover {{
                background-color: #3D3D3D;
            }}
        """)
        
        # 启动
        launch_action = QAction("启动", self)
        launch_action.triggered.connect(lambda: self.launch_requested.emit(self.program))
        menu.addAction(launch_action)
        
        menu.addSeparator()
        
        # 打开安装目录
        open_dir_action = QAction("打开安装目录", self)
        open_dir_action.triggered.connect(self._open_install_dir)
        menu.addAction(open_dir_action)
        
        menu.addSeparator()
        
        # 更改分类
        change_cat_action = QAction("更改分类...", self)
        change_cat_action.triggered.connect(lambda: self.category_change_requested.emit(self.program))
        menu.addAction(change_cat_action)
        
        # 隐藏
        hide_action = QAction("隐藏此程序", self)
        hide_action.triggered.connect(lambda: self.hide_requested.emit(self.program))
        menu.addAction(hide_action)
        
        menu.exec(self.mapToGlobal(pos))
    
    def _open_install_dir(self):
        """打开安装目录"""
        if self.program.install_path and os.path.exists(self.program.install_path):
            os.startfile(self.program.install_path)
        elif self.program.executable_path and os.path.exists(self.program.executable_path):
            os.startfile(os.path.dirname(self.program.executable_path))