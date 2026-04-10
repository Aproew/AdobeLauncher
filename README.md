<div align="center">

<img src="resources/icons/icon_128.png" alt="Adobe Launcher Logo" width="120" height="120">

# Adobe Launcher

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/PyQt6-6.4%2B-green?logo=qt)](https://www.riverbankcomputing.com/software/pyqt/)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**一个现代化的 Adobe 程序启动器，让创意工作更高效**

[功能特性](#-功能特性) • [下载安装](#-下载安装) • [使用指南](#-使用指南) • [构建开发](#-构建开发)

<img src="https://raw.githubusercontent.com/Aproew/AdobeLauncher/main/screenshots/preview.png" alt="Adobe Launcher Preview" width="800">

</div>

---

## ✨ 功能特性

### 🔍 智能扫描
- **自动检测** - 扫描注册表和安装目录，自动发现所有 Adobe 程序
- **多驱动器支持** - 自动检测所有磁盘驱动器（C:/D:/E:/F: 等）
- **版本识别** - 自动识别程序版本号
- **图标提取** - 自动提取程序原生图标
- **智能缓存** - 首次扫描后自动缓存，下次启动秒开

### 📂 分类管理
- **智能分类** - 按功能自动分类（图像/视频/音频/设计/3D等）
- **自定义分类** - 支持手动调整程序分类
- **隐藏程序** - 支持隐藏不常用的程序

### 🚀 快速启动
- **一键启动** - 点击即可启动 Adobe 程序
- **最近使用** - 自动记录最近使用的程序（最多10条）
- **实时搜索** - 快速搜索程序名称

### 🎨 现代化 UI
- **深色主题** - 符合 Adobe 品牌风格的深色界面
- **流畅动画** - 卡片悬停效果、平滑过渡动画
- **响应式布局** - 自适应窗口大小
- **高 DPI 支持** - 完美支持 4K 显示器

---

## 📥 下载安装

### 系统要求

| 项目 | 最低要求 |
|------|---------|
| 操作系统 | Windows 10/11 (64位) |
| 处理器 | 1 GHz 或更快 |
| 内存 | 2 GB RAM |
| 硬盘空间 | 100 MB 可用空间 |
| 其他 | 已安装 Adobe Creative Cloud 或 Creative Suite |

### 安装方式

#### 方式一：安装程序（推荐）

1. 从 [Releases](https://github.com/Aproew/AdobeLauncher/releases) 下载最新版 `AdobeLauncher-Setup-x.x.x.exe`
2. 运行安装程序，按向导完成安装
3. 从开始菜单或桌面快捷方式启动

#### 方式二：便携版

1. 从 [Releases](https://github.com/Aproew/AdobeLauncher/releases) 下载 `AdobeLauncher-Portable-x.x.x.zip`
2. 解压到任意目录
3. 运行 `AdobeLauncher.exe`

#### 方式三：从源码运行

```bash
# 克隆仓库
git clone https://github.com/Aproew/AdobeLauncher.git
cd AdobeLauncher

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

---

## 📖 使用指南

### 基本操作

| 操作 | 说明 |
|------|------|
| **启动程序** | 点击程序卡片上的「启动」按钮或直接点击卡片 |
| **搜索程序** | 在顶部搜索框输入程序名称 |
| **切换分类** | 点击左侧边栏的分类名称 |
| **刷新列表** | 按 `F5` 或点击「刷新列表」按钮（强制重新扫描） |

### 右键菜单

在程序卡片上右键点击，可以：
- 🚀 **启动** - 启动该程序
- 📂 **打开安装目录** - 打开程序所在文件夹
- 🏷️ **更改分类** - 修改程序分类
- 👁️ **隐藏此程序** - 在主界面中隐藏

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `F5` | 刷新程序列表 |
| `Esc` | 返回全部程序视图 / 清除搜索 |
| `Ctrl + F` | 聚焦搜索框 |
| `Ctrl + R` | 刷新 |
| `Ctrl + Q` | 退出程序 |

---

## 🛠️ 构建开发

### 项目结构

```
AdobeLauncher/
├── src/                      # 源代码
│   ├── app.py               # 应用程序入口
│   ├── registry_scanner.py  # 注册表扫描模块
│   ├── program_manager.py   # 程序管理模块
│   ├── ui/                  # UI 组件
│   │   ├── main_window.py   # 主窗口
│   │   ├── program_card.py  # 程序卡片
│   │   ├── category_view.py # 分类视图
│   │   └── styles.py        # 样式定义
│   └── utils/               # 工具模块
│       └── icon_extractor.py # 图标提取
├── resources/               # 资源文件
├── main.py                  # 主入口
├── requirements.txt         # 依赖列表
├── AdobeLauncher.spec       # PyInstaller 配置
└── installer.iss            # Inno Setup 脚本
```

### 技术栈

- **Python 3.8+** - 编程语言
- **PyQt6** - 跨平台 GUI 框架
- **pywin32** - Windows API 访问
- **Pillow** - 图像处理
- **PyInstaller** - 打包工具
- **Inno Setup** - 安装程序制作

### 构建步骤

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 开发调试

```bash
python main.py
```

#### 3. 打包可执行文件

```bash
# 使用 build.bat（推荐）
build.bat

# 或手动打包
pyinstaller AdobeLauncher.spec --clean
```

#### 4. 创建安装程序

1. 安装 [Inno Setup 6.x](https://jrsoftware.org/isinfo.php)
2. 打开 `installer.iss`
3. 点击 Build → Compile
4. 安装程序将生成在 `dist/installer/` 目录

---

## 🎯 支持的 Adobe 程序

### 图像处理
![Photoshop](https://img.shields.io/badge/Photoshop-31A8FF?logo=adobephotoshop&logoColor=white)
![Lightroom](https://img.shields.io/badge/Lightroom-31A8FF?logo=adobelightroom&logoColor=white)
![Bridge](https://img.shields.io/badge/Bridge-FFAA00?logo=adobe&logoColor=white)

### 视频编辑
![Premiere Pro](https://img.shields.io/badge/Premiere_Pro-9999FF?logo=adobepremierepro&logoColor=white)
![After Effects](https://img.shields.io/badge/After_Effects-9999FF?logo=adobeaftereffects&logoColor=white)
![Media Encoder](https://img.shields.io/badge/Media_Encoder-9999FF?logo=adobe&logoColor=white)

### 音频处理
![Audition](https://img.shields.io/badge/Audition-9999FF?logo=adobeaudition&logoColor=white)

### 图形设计
![Illustrator](https://img.shields.io/badge/Illustrator-FF9A00?logo=adobeillustrator&logoColor=white)
![InDesign](https://img.shields.io/badge/InDesign-FF3366?logo=adobeindesign&logoColor=white)
![Dimension](https://img.shields.io/badge/Dimension-FF3366?logo=adobe&logoColor=white)

### UI/UX 设计
![XD](https://img.shields.io/badge/XD-FF61F6?logo=adobexd&logoColor=white)

### 3D 与特效
![Substance 3D](https://img.shields.io/badge/Substance_3D-FF6B6B?logo=adobe&logoColor=white)

### 动画与网页
![Animate](https://img.shields.io/badge/Animate-FF6B6B?logo=adobeanimate&logoColor=white)
![Dreamweaver](https://img.shields.io/badge/Dreamweaver-FF6B6B?logo=adobedreamweaver&logoColor=white)

### 文档处理
![Acrobat](https://img.shields.io/badge/Acrobat-EC1C24?logo=adobeacrobatreader&logoColor=white)

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## ❓ 常见问题

### 为什么首次启动比较慢？
首次启动时，程序需要扫描注册表和文件系统来查找所有已安装的 Adobe 程序。这个过程可能需要几十秒，取决于您的系统性能。

### 程序安装在 D/E/F 盘能扫描到吗？
可以！程序会自动检测系统中的所有磁盘驱动器，并在以下位置查找 Adobe 程序：
- 所有驱动器的 `\Adobe` 目录
- 所有驱动器的 `\Program Files\Adobe` 目录
- 所有驱动器的 `\Program Files (x86)\Adobe` 目录
- Windows 注册表中记录的安装位置

### 为什么第二次启动很快？
程序会自动缓存扫描结果。从第二次启动开始，程序会直接从缓存加载，实现秒开体验。

### 如何更新程序列表？
如果您安装了新的 Adobe 程序，可以：
- 点击左侧「刷新列表」按钮
- 或按 `F5` 键
这将强制重新扫描并更新缓存。

### 缓存会过期吗？
缓存会在 30 天后自动失效，下次启动时会自动重新扫描。您也可以手动刷新来更新缓存。

---

## 📝 更新日志

### [v1.0.0] - 2026-04-10

#### 新增
- ✨ 初始版本发布
- 🔍 自动扫描注册表和安装目录
- 📂 智能分类管理
- 🕐 最近使用记录
- 🔎 实时搜索功能
- 🎨 现代化深色 UI
- ✨ 流畅动画效果
- 💾 智能缓存机制（首次扫描后秒开）

---

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证

```
Copyright (c) 2026 Adobe Launcher Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

## 🙏 致谢

- [PyQt](https://www.riverbankcomputing.com/software/pyqt/) - 强大的 Python GUI 框架
- [Inno Setup](https://jrsoftware.org/isinfo.php) - 优秀的安装程序制作工具
- [Adobe](https://www.adobe.com/) - 创意软件的领导者

---

<div align="center">

**Made with ❤️ by Aproew**

[⭐ Star this project](https://github.com/Aproew/AdobeLauncher) • [🐛 Report Bug](https://github.com/Aproew/AdobeLauncher/issues) • [💡 Request Feature](https://github.com/Aproew/AdobeLauncher/issues)

</div>
