# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 配置文件
用于打包Adobe Launcher为独立的Windows可执行文件
"""

import sys
import os

# 项目根目录
root = os.path.abspath('.')

# 分析依赖
a = Analysis(
    ['main.py'],
    pathex=[root, os.path.join(root, 'src')],
    binaries=[],
    datas=[
        # 包含资源文件
        ('resources/icons', 'resources/icons'),
    ],
    hiddenimports=[
        'winreg',
        'win32api',
        'win32con',
        'win32gui',
        'win32ui',
        'PyQt6.sip',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不必要的模块以减小体积
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'tkinter',
        'unittest',
        'pydoc',
        'email',
        'http',
        'xml',
        'xmlrpc',
        'html',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# 去除重复文件
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# 创建可执行文件
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AdobeLauncher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Windows GUI应用，不显示控制台
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # 图标
    icon=os.path.join(root, 'resources', 'icons', 'icon.ico'),
    # 版本信息
    version='version.txt',
    # 清单文件（UAC设置）
    manifest='manifest.xml',
)

# 收集所有内容
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AdobeLauncher'
)