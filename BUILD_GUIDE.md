# Adobe Launcher 打包指南

本文档介绍如何将 Adobe Launcher 打包为可执行的安装程序。

## 前置要求

1. **Python 3.8+** 已安装
2. **PyInstaller** 已安装 (`pip install pyinstaller`)
3. **Inno Setup 6.x** 已安装
   - 下载地址：https://jrsoftware.org/isdl.php
   - 安装路径：`C:\Program Files (x86)\Inno Setup 6\`

## 打包步骤

### 方法一：使用一键打包脚本（推荐）

```batch
build.bat
```

这个脚本会：
1. 清理旧的构建文件
2. 安装依赖
3. 使用 PyInstaller 打包
4. 复制资源文件
5. 创建便携版

### 方法二：手动打包

#### 步骤 1：安装依赖

```bash
pip install -r requirements.txt
```

#### 步骤 2：打包为 EXE

```bash
pyinstaller AdobeLauncher.spec --clean
```

或者使用命令行参数：

```bash
pyinstaller --clean --noconfirm --windowed --icon=resources/icons/icon.ico --name=AdobeLauncher --add-data="resources/icons;resources/icons" main.py
```

#### 步骤 3：复制资源文件

```batch
xcopy /e /i /q resources\icons dist\AdobeLauncher\resources\icons\
```

### 方法三：创建安装程序

#### 使用脚本（推荐）

```batch
build_installer.bat
```

#### 手动创建

1. 确保已完成上述打包步骤（dist\AdobeLauncher 目录存在）
2. 打开 Inno Setup Compiler
3. 打开 `installer.iss` 文件
4. 点击 **Build** → **Compile**
5. 安装程序将生成在 `dist\installer\` 目录

## 输出文件

打包完成后，会生成以下文件：

```
dist/
├── AdobeLauncher/              # 标准版（文件夹形式）
│   ├── AdobeLauncher.exe       # 主程序
│   ├── _internal/              # Python 依赖
│   └── resources/              # 资源文件
│
├── AdobeLauncher-Portable/     # 便携版（复制）
│
└── installer/                  # 安装程序
    └── AdobeLauncher-Setup-1.0.0.exe
```

## 常见问题

### 1. 打包后程序无法启动

**可能原因**：
- 缺少依赖文件
- 资源文件路径错误

**解决方法**：
```bash
# 检查 _internal 目录是否存在
# 检查 resources 目录是否在正确位置

# 重新打包
rmdir /s /q build dist
pyinstaller AdobeLauncher.spec --clean
```

### 2. 图标无法显示

**可能原因**：
- 图标文件未正确包含
- 图标路径错误

**解决方法**：
```bash
# 确保 resources\icons\icon.ico 存在
# 检查打包后的 dist\AdobeLauncher\resources\icons\ 目录
```

### 3. 安装程序编译失败

**可能原因**：
- Inno Setup 未安装
- dist 目录不存在
- 文件路径错误

**解决方法**：
```bash
# 检查 Inno Setup 安装路径
# 确保已运行 build.bat 生成 dist 目录
# 检查 installer.iss 中的路径配置
```

### 4. 程序启动后闪退

**可能原因**：
- 缺少 PyQt6 平台插件
- 缺少 Windows 运行时库

**解决方法**：
- 确保 PyInstaller 正确打包了所有依赖
- 检查 `_internal\PyQt6\Qt6\plugins\platforms\` 目录是否存在 `qwindows.dll`

## 文件说明

| 文件 | 用途 |
|------|------|
| `build.bat` | 一键打包脚本 |
| `build_installer.bat` | 创建安装程序脚本 |
| `installer.iss` | Inno Setup 安装脚本 |
| `AdobeLauncher.spec` | PyInstaller 配置文件 |
| `BUILD_GUIDE.md` | 本指南 |

## 发布检查清单

在发布前，请确认：

- [ ] 程序能在干净的环境中正常运行
- [ ] 所有图标和资源文件正确显示
- [ ] 安装程序能正常安装和卸载
- [ ] 卸载后无残留文件
- [ ] 版本号已更新
- [ ] README.md 已更新

## 联系方式

如有问题，请提交 Issue 或联系开发团队。
