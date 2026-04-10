"""
Adobe Launcher 应用程序
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QFontDatabase

from .ui.main_window import MainWindow


class AdobeLauncherApp:
    """Adobe Launcher应用程序"""
    
    def __init__(self):
        self.app = None
        self.window = None
    
    def run(self):
        """运行应用程序"""
        # 启用高DPI支持
        if hasattr(Qt, 'AA_EnableHighDpiScaling'):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
        if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
            QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
        
        # 创建应用
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Adobe Launcher")
        self.app.setApplicationVersion("1.0.0")
        self.app.setOrganizationName("AdobeLauncher")
        
        # 设置全局字体
        self._setup_fonts()
        
        # 创建主窗口
        self.window = MainWindow()
        self.window.show()
        
        # 运行应用
        return self.app.exec()
    
    def _setup_fonts(self):
        """设置字体"""
        # 尝试使用Segoe UI（Windows）或系统默认字体
        # QFontDatabase.families() 是静态方法
        try:
            available_families = QFontDatabase.families()
            
            if "Segoe UI" in available_families:
                font = QFont("Segoe UI", 10)
            elif "Microsoft YaHei" in available_families:
                font = QFont("Microsoft YaHei", 10)
            else:
                font = QFont("Arial", 10)
        except Exception:
            # 如果出错，使用默认字体
            font = QFont("Arial", 10)
        
        self.app.setFont(font)


def main():
    """主入口函数"""
    app = AdobeLauncherApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()