"""
UI样式定义
现代化深色主题设计
"""

# 主色调
PRIMARY_COLOR = "#FF0000"          # Adobe红
PRIMARY_HOVER = "#CC0000"          # 悬停红
PRIMARY_LIGHT = "#FF3333"          # 浅红

# 背景色
BACKGROUND_DARK = "#1A1A1A"        # 主背景
BACKGROUND_CARD = "#2D2D2D"        # 卡片背景
BACKGROUND_HOVER = "#3D3D3D"       # 悬停背景
BACKGROUND_PRESSED = "#4D4D4D"     # 按下背景

# 文字颜色
TEXT_PRIMARY = "#FFFFFF"           # 主文字
TEXT_SECONDARY = "#B3B3B3"         # 次要文字
TEXT_DISABLED = "#666666"          # 禁用文字

# 边框颜色
BORDER_COLOR = "#404040"           # 边框
BORDER_HOVER = "#505050"           # 悬停边框

# 类别颜色
CATEGORY_COLORS = {
    "image": "#FF6B35",      # 橙红色 - 图像处理
    "video": "#E63946",      # 红色 - 视频编辑
    "audio": "#F77F00",      # 橙色 - 音频处理
    "design": "#9D4EDD",     # 紫色 - 图形设计
    "uiux": "#00B4D8",       # 青色 - UI/UX设计
    "3d": "#4361EE",         # 蓝色 - 3D与特效
    "document": "#E63946",   # 红色 - PDF与文档
    "animation": "#F72585",  # 粉色 - 动画制作
    "web": "#7209B7",        # 深紫色 - 网页设计
    "development": "#2EC4B6", # 青绿色 - 开发工具
    "other": "#6C757D"       # 灰色 - 其他
}

# 主样式表
MAIN_STYLE = f"""
QMainWindow {{
    background-color: {BACKGROUND_DARK};
    color: {TEXT_PRIMARY};
}}

QWidget {{
    background-color: {BACKGROUND_DARK};
    color: {TEXT_PRIMARY};
    font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
    font-size: 13px;
}}

/* 滚动条样式 */
QScrollBar:vertical {{
    background-color: {BACKGROUND_DARK};
    width: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:vertical {{
    background-color: {BORDER_COLOR};
    border-radius: 6px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {BORDER_HOVER};
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background-color: {BACKGROUND_DARK};
    height: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:horizontal {{
    background-color: {BORDER_COLOR};
    border-radius: 6px;
    min-width: 30px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {BORDER_HOVER};
}}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* 按钮样式 */
QPushButton {{
    background-color: {BACKGROUND_CARD};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {BACKGROUND_HOVER};
    border-color: {BORDER_HOVER};
}}

QPushButton:pressed {{
    background-color: {BACKGROUND_PRESSED};
}}

QPushButton:disabled {{
    background-color: {BACKGROUND_DARK};
    color: {TEXT_DISABLED};
    border-color: {BORDER_COLOR};
}}

/* 主要按钮 */
QPushButton.primary {{
    background-color: {PRIMARY_COLOR};
    color: white;
    border: none;
}}

QPushButton.primary:hover {{
    background-color: {PRIMARY_HOVER};
}}

/* 输入框样式 */
QLineEdit {{
    background-color: {BACKGROUND_CARD};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 10px 15px;
    selection-background-color: {PRIMARY_COLOR};
}}

QLineEdit:focus {{
    border-color: {PRIMARY_COLOR};
}}

QLineEdit::placeholder {{
    color: {TEXT_SECONDARY};
}}

/* 列表样式 */
QListWidget {{
    background-color: {BACKGROUND_DARK};
    border: none;
    outline: none;
}}

QListWidget::item {{
    background-color: transparent;
    border-radius: 8px;
    padding: 10px;
    margin: 2px 5px;
}}

QListWidget::item:hover {{
    background-color: {BACKGROUND_HOVER};
}}

QListWidget::item:selected {{
    background-color: {PRIMARY_COLOR};
}}

/* 标签样式 */
QLabel {{
    color: {TEXT_PRIMARY};
    background-color: transparent;
}}

QLabel.title {{
    font-size: 24px;
    font-weight: bold;
    color: {TEXT_PRIMARY};
}}

QLabel.subtitle {{
    font-size: 14px;
    color: {TEXT_SECONDARY};
}}

/* 工具提示 */
QToolTip {{
    background-color: {BACKGROUND_CARD};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 8px;
}}

/* 菜单样式 */
QMenu {{
    background-color: {BACKGROUND_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 5px;
}}

QMenu::item {{
    padding: 8px 25px;
    border-radius: 6px;
}}

QMenu::item:hover {{
    background-color: {BACKGROUND_HOVER};
}}

QMenu::separator {{
    height: 1px;
    background-color: {BORDER_COLOR};
    margin: 5px 10px;
}}

/* 标签页样式 */
QTabWidget::pane {{
    border: none;
    background-color: {BACKGROUND_DARK};
}}

QTabBar::tab {{
    background-color: transparent;
    color: {TEXT_SECONDARY};
    padding: 10px 20px;
    border: none;
    border-bottom: 2px solid transparent;
}}

QTabBar::tab:hover {{
    color: {TEXT_PRIMARY};
}}

QTabBar::tab:selected {{
    color: {PRIMARY_COLOR};
    border-bottom-color: {PRIMARY_COLOR};
}}

/* 进度条 */
QProgressBar {{
    background-color: {BACKGROUND_CARD};
    border-radius: 4px;
    text-align: center;
    color: {TEXT_PRIMARY};
}}

QProgressBar::chunk {{
    background-color: {PRIMARY_COLOR};
    border-radius: 4px;
}}
"""

# 程序卡片样式
CARD_STYLE = f"""
QFrame#programCard {{
    background-color: {BACKGROUND_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
}}

QFrame#programCard:hover {{
    background-color: {BACKGROUND_HOVER};
    border-color: {BORDER_HOVER};
}}
"""

# 侧边栏样式
SIDEBAR_STYLE = f"""
QFrame#sidebar {{
    background-color: {BACKGROUND_CARD};
    border-right: 1px solid {BORDER_COLOR};
}}
"""

# 搜索框样式
SEARCH_STYLE = f"""
QLineEdit#searchBox {{
    background-color: {BACKGROUND_CARD};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 25px;
    padding: 12px 20px 12px 45px;
    font-size: 14px;
}}

QLineEdit#searchBox:focus {{
    border-color: {PRIMARY_COLOR};
    background-color: {BACKGROUND_HOVER};
}}
"""

# 类别标签样式
def get_category_style(category: str) -> str:
    """获取类别标签样式"""
    color = CATEGORY_COLORS.get(category, CATEGORY_COLORS["other"])
    return f"""
    QLabel#categoryLabel {{
        background-color: {color}20;
        color: {color};
        border: 1px solid {color}40;
        border-radius: 4px;
        padding: 4px 10px;
        font-size: 11px;
        font-weight: bold;
    }}
    """


# 动画相关样式
ANIMATION_STYLE = """
/* 淡入动画效果 */
@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

/* 缩放动画效果 */
@keyframes scaleIn {
    from { transform: scale(0.9); opacity: 0; }
    to { transform: scale(1); opacity: 1; }
}
"""