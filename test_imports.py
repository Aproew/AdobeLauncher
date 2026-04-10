#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导入测试脚本
用于验证所有模块是否能正确导入
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """测试所有导入"""
    errors = []
    
    print("=" * 50)
    print("Adobe Launcher 模块导入测试")
    print("=" * 50)
    print()
    
    # 测试注册表扫描模块
    try:
        from registry_scanner import RegistryScanner, AdobeProgram
        print("✓ registry_scanner 模块导入成功")
    except Exception as e:
        errors.append(f"✗ registry_scanner 模块导入失败: {e}")
    
    # 测试程序管理模块
    try:
        from program_manager import ProgramManager, ScanThread
        print("✓ program_manager 模块导入成功")
    except Exception as e:
        errors.append(f"✗ program_manager 模块导入失败: {e}")
    
    # 测试UI模块
    try:
        from ui.styles import MAIN_STYLE, CATEGORY_COLORS
        print("✓ ui.styles 模块导入成功")
    except Exception as e:
        errors.append(f"✗ ui.styles 模块导入失败: {e}")
    
    try:
        from ui.program_card import ProgramCard
        print("✓ ui.program_card 模块导入成功")
    except Exception as e:
        errors.append(f"✗ ui.program_card 模块导入失败: {e}")
    
    try:
        from ui.category_view import CategoryView, GridView
        print("✓ ui.category_view 模块导入成功")
    except Exception as e:
        errors.append(f"✗ ui.category_view 模块导入失败: {e}")
    
    try:
        from ui.main_window import MainWindow
        print("✓ ui.main_window 模块导入成功")
    except Exception as e:
        errors.append(f"✗ ui.main_window 模块导入失败: {e}")
    
    # 测试工具模块
    try:
        from utils.icon_extractor import IconCache
        print("✓ utils.icon_extractor 模块导入成功")
    except Exception as e:
        errors.append(f"✗ utils.icon_extractor 模块导入失败: {e}")
    
    # 测试主应用模块
    try:
        from app import AdobeLauncherApp
        print("✓ app 模块导入成功")
    except Exception as e:
        errors.append(f"✗ app 模块导入失败: {e}")
    
    print()
    print("=" * 50)
    
    if errors:
        print(f"发现 {len(errors)} 个错误:")
        for error in errors:
            print(f"  {error}")
        return False
    else:
        print("所有模块导入成功！")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)