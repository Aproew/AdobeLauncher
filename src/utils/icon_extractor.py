"""
图标提取工具
用于从可执行文件中提取图标
"""

import os
import struct
from typing import Optional, Tuple
from PyQt6.QtCore import QByteArray, QBuffer, QIODevice, Qt
from PyQt6.QtGui import QIcon, QPixmap, QImage


def extract_icon_from_exe(exe_path: str, size: int = 64) -> Optional[QIcon]:
    """
    从可执行文件提取图标
    
    Args:
        exe_path: 可执行文件路径
        size: 图标大小
    
    Returns:
        QIcon对象，如果提取失败则返回None
    """
    if not os.path.exists(exe_path):
        return None
    
    try:
        # 使用Windows API提取图标
        import win32ui
        import win32gui
        import win32con
        import win32api
        
        # 使用ExtractIconEx提取图标
        ico_x = win32api.GetSystemMetrics(win32con.SM_CXICON)
        ico_y = win32api.GetSystemMetrics(win32con.SM_CYICON)
        
        large, small = win32gui.ExtractIconEx(exe_path, 0)
        
        if large:
            # 使用大图标
            hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0))
            hbmp = win32ui.CreateBitmap()
            hbmp.CreateCompatibleBitmap(hdc, size, size)
            hdc = hdc.CreateCompatibleDC()
            
            hdc.SelectObject(hbmp)
            hdc.DrawIcon((0, 0), large[0])
            
            # 转换为QPixmap
            bmpinfo = hbmp.GetInfo()
            bmpstr = hbmp.GetBitmapBits(True)
            
            image = QImage(bmpstr, bmpinfo['bmWidth'], bmpinfo['bmHeight'], QImage.Format.Format_ARGB32)
            pixmap = QPixmap.fromImage(image)
            
            # 清理
            win32gui.DestroyIcon(large[0])
            if small:
                win32gui.DestroyIcon(small[0])
            
            if not pixmap.isNull():
                return QIcon(pixmap)
        
        elif small:
            # 使用小图标
            hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0))
            hbmp = win32ui.CreateBitmap()
            hbmp.CreateCompatibleBitmap(hdc, size, size)
            hdc = hdc.CreateCompatibleDC()
            
            hdc.SelectObject(hbmp)
            hdc.DrawIcon((0, 0), small[0])
            
            # 转换为QPixmap
            bmpinfo = hbmp.GetInfo()
            bmpstr = hbmp.GetBitmapBits(True)
            
            image = QImage(bmpstr, bmpinfo['bmWidth'], bmpinfo['bmHeight'], QImage.Format.Format_ARGB32)
            pixmap = QPixmap.fromImage(image)
            
            # 清理
            win32gui.DestroyIcon(small[0])
            
            if not pixmap.isNull():
                return QIcon(pixmap)
                
    except Exception as e:
        print(f"提取图标失败 {exe_path}: {e}")
    
    return None


def get_file_icon(file_path: str, size: int = 64) -> Optional[QIcon]:
    """
    获取文件图标
    
    Args:
        file_path: 文件路径
        size: 图标大小
    
    Returns:
        QIcon对象
    """
    if not os.path.exists(file_path):
        return None
    
    try:
        from PyQt6.QtWidgets import QFileIconProvider
        from PyQt6.QtCore import QFileInfo
        
        provider = QFileIconProvider()
        file_info = QFileInfo(file_path)
        icon = provider.icon(file_info)
        
        if not icon.isNull():
            return icon
    except Exception as e:
        print(f"获取文件图标失败 {file_path}: {e}")
    
    return None


def create_default_icon(name: str, size: int = 64) -> QIcon:
    """
    创建默认图标
    
    Args:
        name: 程序名称（用于生成颜色）
        size: 图标大小
    
    Returns:
        QIcon对象
    """
    from PyQt6.QtGui import QPainter, QFont, QColor
    
    # 根据名称生成颜色
    colors = [
        "#FF0000", "#00FF00", "#0000FF", "#FFFF00",
        "#FF00FF", "#00FFFF", "#FFA500", "#800080",
        "#FF4500", "#32CD32", "#1E90FF", "#FFD700"
    ]
    
    # 使用名称的哈希值选择颜色
    color_index = hash(name) % len(colors)
    color = colors[color_index]
    
    # 创建带文字的图标
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor(color))
    
    # 绘制首字母
    painter = QPainter(pixmap)
    painter.setPen(QColor("white"))
    painter.setFont(QFont("Segoe UI", size // 2, QFont.Weight.Bold))
    
    text = name[0].upper() if name else "A"
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, text)
    painter.end()
    
    return QIcon(pixmap)


class IconCache:
    """图标缓存"""
    
    _cache = {}
    _max_size = 100
    
    @classmethod
    def get_icon(cls, path: str, size: int = 64) -> QIcon:
        """获取图标（带缓存）"""
        cache_key = f"{path}_{size}"
        
        if cache_key in cls._cache:
            return cls._cache[cache_key]
        
        # 尝试提取图标
        icon = extract_icon_from_exe(path, size)
        
        if icon is None:
            icon = get_file_icon(path, size)
        
        if icon is None:
            icon = create_default_icon(os.path.basename(path), size)
        
        # 缓存图标
        cls._cache[cache_key] = icon
        
        # 限制缓存大小
        if len(cls._cache) > cls._max_size:
            # 移除最早的项
            oldest_key = next(iter(cls._cache))
            del cls._cache[oldest_key]
        
        return icon
    
    @classmethod
    def clear_cache(cls):
        """清空缓存"""
        cls._cache.clear()