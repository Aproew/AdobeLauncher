"""
分类视图组件
按类别显示程序
"""

from typing import List, Dict, Callable
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QScrollArea, QGridLayout, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup

from ..registry_scanner import AdobeProgram
from .program_card import ProgramCard
from .styles import CATEGORY_COLORS


class CategorySection(QFrame):
    """类别区块"""
    
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    
    def __init__(self, category_id: str, category_name: str, parent=None):
        super().__init__(parent)
        self.category_id = category_id
        self.category_name = category_name
        self.program_cards: List[ProgramCard] = []
        self._setup_ui()
    
    def _setup_ui(self):
        """设置UI"""
        self.setStyleSheet("""
            background: transparent;
            border: none;
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        # 标题栏
        header = QHBoxLayout()
        
        # 类别名称
        color = CATEGORY_COLORS.get(self.category_id, "#666666")
        self.title_label = QLabel(self.category_name)
        self.title_label.setStyleSheet(f"""
            font-size: 18px;
            font-weight: bold;
            color: {color};
            background: transparent;
        """)
        header.addWidget(self.title_label)
        
        # 数量标签
        self.count_label = QLabel("0")
        self.count_label.setStyleSheet(f"""
            font-size: 12px;
            color: #888888;
            background: transparent;
            padding-left: 10px;
        """)
        header.addWidget(self.count_label)
        
        header.addStretch()
        
        layout.addLayout(header)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"background-color: {color}40; max-height: 1px;")
        layout.addWidget(line)
        
        # 程序网格
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setFixedHeight(260)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)
        
        self.grid_widget = QWidget()
        self.grid_layout = QHBoxLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(0, 10, 0, 10)
        self.grid_layout.setSpacing(15)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        self.scroll_area.setWidget(self.grid_widget)
        layout.addWidget(self.scroll_area)
    
    def add_program(self, program: AdobeProgram):
        """添加程序"""
        card = ProgramCard(program)
        card.clicked.connect(self.program_clicked.emit)
        card.launch_requested.connect(self.program_launch.emit)
        card.category_change_requested.connect(self.program_category_change.emit)
        card.hide_requested.connect(self.program_hide.emit)
        
        self.program_cards.append(card)
        self.grid_layout.addWidget(card)
        
        # 更新数量
        self.count_label.setText(str(len(self.program_cards)))
    
    def clear_programs(self):
        """清空程序"""
        for card in self.program_cards:
            card.deleteLater()
        self.program_cards.clear()
        self.count_label.setText("0")
    
    def has_programs(self) -> bool:
        """是否有程序"""
        return len(self.program_cards) > 0


class CategoryView(QWidget):
    """分类视图"""
    
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sections: Dict[str, CategorySection] = {}
        self._setup_ui()
    
    def _setup_ui(self):
        """设置UI"""
        self.setStyleSheet("background: transparent;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)
        
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(20)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        scroll.setWidget(self.content_widget)
        layout.addWidget(scroll)
    
    def set_programs(self, programs: List[AdobeProgram], categories: Dict[str, str]):
        """设置程序列表"""
        # 清空现有内容
        self._clear_sections()
        
        # 按类别分组
        programs_by_category: Dict[str, List[AdobeProgram]] = {}
        for program in programs:
            cat = program.category
            if cat not in programs_by_category:
                programs_by_category[cat] = []
            programs_by_category[cat].append(program)
        
        # 按预设顺序创建类别区块
        category_order = [
            "image", "video", "audio", "design", "uiux",
            "3d", "document", "animation", "web", "development", "other"
        ]
        
        # 创建动画组
        self.animation_group = QParallelAnimationGroup()
        
        for cat_id in category_order:
            if cat_id in programs_by_category and programs_by_category[cat_id]:
                cat_name = categories.get(cat_id, cat_id)
                section = self._create_section(cat_id, cat_name, programs_by_category[cat_id])
                
                # 添加入场动画
                animation = QPropertyAnimation(section, b"maximumHeight")
                animation.setDuration(300)
                animation.setStartValue(0)
                animation.setEndValue(section.sizeHint().height())
                animation.setEasingCurve(QEasingCurve.Type.OutCubic)
                self.animation_group.addAnimation(animation)
        
        # 添加自定义类别
        for cat_id, cat_programs in programs_by_category.items():
            if cat_id not in category_order:
                cat_name = categories.get(cat_id, cat_id)
                section = self._create_section(cat_id, cat_name, cat_programs)
        
        # 启动动画
        if self.animation_group.animationCount() > 0:
            self.animation_group.start()
    
    def _create_section(self, cat_id: str, cat_name: str, programs: List[AdobeProgram]) -> CategorySection:
        """创建类别区块"""
        section = CategorySection(cat_id, cat_name)
        section.program_clicked.connect(self.program_clicked.emit)
        section.program_launch.connect(self.program_launch.emit)
        section.program_category_change.connect(self.program_category_change.emit)
        section.program_hide.connect(self.program_hide.emit)
        
        for program in programs:
            section.add_program(program)
        
        self.sections[cat_id] = section
        self.content_layout.addWidget(section)
        
        return section
    
    def _clear_sections(self):
        """清空所有区块"""
        for section in self.sections.values():
            section.deleteLater()
        self.sections.clear()
    
    def update_program(self, program: AdobeProgram):
        """更新程序显示"""
        # 如果类别改变，需要重新加载
        self.refresh()
    
    def refresh(self):
        """刷新视图"""
        # 子类可以重写此方法
        pass


class GridView(QWidget):
    """网格视图（用于搜索结果显示）"""
    
    program_clicked = pyqtSignal(AdobeProgram)
    program_launch = pyqtSignal(AdobeProgram)
    program_category_change = pyqtSignal(AdobeProgram)
    program_hide = pyqtSignal(AdobeProgram)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.program_cards: List[ProgramCard] = []
        self._setup_ui()
    
    def _setup_ui(self):
        """设置UI"""
        self.setStyleSheet("background: transparent;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        self.title_label = QLabel("搜索结果")
        self.title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: white;
            background: transparent;
            margin-bottom: 15px;
        """)
        layout.addWidget(self.title_label)
        
        # 网格布局
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)
        
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(20)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        
        scroll.setWidget(self.grid_widget)
        layout.addWidget(scroll)
    
    def set_programs(self, programs: List[AdobeProgram], title: str = "搜索结果"):
        """设置程序列表"""
        self.title_label.setText(title)
        
        # 清空现有卡片
        for card in self.program_cards:
            card.deleteLater()
        self.program_cards.clear()
        
        # 添加新卡片
        columns = 4  # 每行4个
        for i, program in enumerate(programs):
            card = ProgramCard(program)
            card.clicked.connect(self.program_clicked.emit)
            card.launch_requested.connect(self.program_launch.emit)
            card.category_change_requested.connect(self.program_category_change.emit)
            card.hide_requested.connect(self.program_hide.emit)
            
            self.program_cards.append(card)
            row = i // columns
            col = i % columns
            self.grid_layout.addWidget(card, row, col)
    
    def clear(self):
        """清空"""
        for card in self.program_cards:
            card.deleteLater()
        self.program_cards.clear()
        self.title_label.setText("")