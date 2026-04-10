#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adobe Launcher
==============

一个现代化的Adobe程序启动器，支持自动扫描、分类管理和最近使用记录。

作者: Adobe Launcher Team
版本: 1.0.0
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.app import main

if __name__ == "__main__":
    main()