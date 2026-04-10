# Adobe Launcher 项目总结

## 📋 项目概述

Adobe Launcher 是一个专为Windows平台设计的现代化Adobe程序启动器，提供自动扫描、智能分类、快速启动和最近使用记录等功能。

## ✅ 已实现功能

### 核心功能

| 功能 | 状态 | 说明 |
|------|------|------|
| 自动扫描注册表 | ✅ | 扫描Windows注册表获取已安装的Adobe程序及版本号 |
| 程序启动 | ✅ | 一键启动Adobe程序，自动提取原生图标 |
| 程序管理 | ✅ | 支持添加、隐藏、管理程序 |
| 自动分类 | ✅ | 按功能自动分类（图像/视频/音频/设计等） |
| 手动分类 | ✅ | 支持自定义程序分类 |
| 最近使用 | ✅ | 记录并显示最近使用的程序 |
| 搜索功能 | ✅ | 实时搜索程序名称和版本 |

### UI特性

| 特性 | 状态 | 说明 |
|------|------|------|
| 现代化设计 | ✅ | 深色主题，Adobe品牌风格 |
| 流畅动画 | ✅ | 卡片悬停效果、平滑过渡 |
| 响应式布局 | ✅ | 自适应窗口大小 |
| 直观交互 | ✅ | 清晰的视觉反馈 |
| 右键菜单 | ✅ | 丰富的上下文菜单 |
| 进度指示 | ✅ | 扫描进度对话框 |

### 技术实现

| 技术 | 用途 |
|------|------|
| Python 3.8+ | 编程语言 |
| PyQt6 | GUI框架 |
| winreg | Windows注册表访问 |
| pywin32 | Windows API访问 |
| Pillow | 图像处理 |
| PyInstaller | 打包工具 |
| Inno Setup | 安装程序制作 |

## 📁 项目结构

```
AdobeLauncher/
├── src/                          # 源代码
│   ├── __init__.py              # 包初始化
│   ├── app.py                   # 应用程序入口
│   ├── registry_scanner.py      # 注册表扫描模块 (380行)
│   ├── program_manager.py       # 程序管理模块 (220行)
│   ├── ui/                      # UI组件
│   │   ├── __init__.py
│   │   ├── main_window.py       # 主窗口 (450行)
│   │   ├── program_card.py      # 程序卡片 (280行)
│   │   ├── category_view.py     # 分类视图 (320行)
│   │   └── styles.py            # 样式定义 (200行)
│   └── utils/                   # 工具模块
│       ├── __init__.py
│       └── icon_extractor.py    # 图标提取工具 (120行)
├── resources/                   # 资源文件
│   └── icons/                   # 图标文件 (8个文件)
├── main.py                      # 主入口点
├── requirements.txt             # Python依赖
├── setup.py                     # 安装脚本
├── AdobeLauncher.spec           # PyInstaller配置
├── installer.iss                # Inno Setup安装脚本
├── build.bat                    # 构建脚本
├── run.bat                      # 运行脚本
├── test_imports.py              # 导入测试
├── README.md                    # 项目说明
├── PACKAGING.md                 # 打包指南
├── LICENSE                      # MIT许可证
├── version.txt                  # 版本信息
├── manifest.xml                 # Windows清单
└── .gitignore                   # Git忽略规则
```

## 📊 代码统计

| 类型 | 文件数 | 代码行数 |
|------|--------|----------|
| Python源代码 | 11 | ~2000行 |
| 配置文件 | 8 | ~500行 |
| 文档 | 3 | ~800行 |
| 脚本 | 2 | ~150行 |
| **总计** | **24** | **~3450行** |

## 🎯 支持的Adobe程序

### 图像处理
- Adobe Photoshop
- Adobe Lightroom
- Adobe Bridge
- Adobe Camera Raw

### 视频编辑
- Adobe Premiere Pro
- Adobe After Effects
- Adobe Media Encoder
- Adobe Character Animator
- Adobe Prelude

### 音频处理
- Adobe Audition

### 图形设计
- Adobe Illustrator
- Adobe InDesign
- Adobe Dimension
- Adobe Fresco

### UI/UX设计
- Adobe XD

### 3D与特效
- Adobe Substance 3D Painter
- Adobe Substance 3D Designer
- Adobe Substance 3D Sampler
- Adobe Substance 3D Stager
- Adobe Aero

### 文档处理
- Adobe Acrobat

### 动画制作
- Adobe Animate

### 网页设计
- Adobe Dreamweaver

## 🔧 构建和打包

### 快速开始

```batch
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行程序（开发模式）
python main.py

# 3. 构建EXE
build.bat

# 4. 创建安装程序（需要Inno Setup）
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

### 输出文件

构建完成后将生成：
- `dist/AdobeLauncher/` - 标准版
- `dist/AdobeLauncher-Portable/` - 便携版
- `dist/installer/AdobeLauncher-Setup-1.0.0.exe` - 安装程序

## 💡 使用说明

### 基本操作

1. **启动** - 运行AdobeLauncher.exe，自动扫描Adobe程序
2. **浏览** - 在分类视图中查看所有程序
3. **启动程序** - 点击"启动"按钮或程序卡片
4. **搜索** - 在顶部搜索框输入程序名称

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| F5 | 刷新程序列表 |
| Esc | 返回全部程序 / 清除搜索 |
| Ctrl+F | 聚焦搜索框 |

## 🔮 未来扩展

可能的改进方向：

1. **插件系统** - 支持第三方插件扩展
2. **主题定制** - 更多主题和配色方案
3. **云同步** - 设置和最近使用记录云同步
4. **项目关联** - 关联最近打开的项目文件
5. **性能优化** - 更快的扫描速度和启动速度
6. **多语言** - 支持更多语言
7. **更新检查** - 自动检查Adobe程序更新

## 📄 许可证

本项目采用 MIT 许可证 - 详见 LICENSE 文件

## 🙏 致谢

- PyQt Team - 优秀的GUI框架
- Inno Setup Team - 强大的安装程序制作工具
- Adobe - 创意软件的领导者

---

**项目完成日期**: 2024年
**版本**: 1.0.0
**作者**: Adobe Launcher Team