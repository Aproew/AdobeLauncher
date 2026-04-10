# Adobe Launcher 打包指南

本文档详细介绍如何将Adobe Launcher打包为Windows可执行文件和安装程序。

## 📦 打包方式

### 方式一：使用 build.bat（推荐）

最简单的方式是使用提供的构建脚本：

```batch
build.bat
```

此脚本会自动完成以下步骤：
1. 清理旧的构建文件
2. 安装依赖
3. 使用PyInstaller打包
4. 复制资源文件
5. 创建便携版

### 方式二：手动打包

#### 步骤1：安装依赖

```bash
pip install -r requirements.txt
```

#### 步骤2：使用PyInstaller打包

```bash
pyinstaller AdobeLauncher.spec --clean
```

或者使用命令行参数：

```bash
pyinstaller ^
    --clean ^
    --noconfirm ^
    --windowed ^
    --icon=resources/icons/icon.ico ^
    --name=AdobeLauncher ^
    --add-data="resources/icons;resources/icons" ^
    --hidden-import=winreg ^
    --hidden-import=win32api ^
    --hidden-import=win32con ^
    --hidden-import=win32gui ^
    --hidden-import=PyQt6.sip ^
    --hidden-import=PyQt6.QtCore ^
    --hidden-import=PyQt6.QtGui ^
    --hidden-import=PyQt6.QtWidgets ^
    --hidden-import=PyQt6.QtWinExtras ^
    --exclude-module=matplotlib ^
    --exclude-module=numpy ^
    --exclude-module=pandas ^
    --exclude-module=scipy ^
    --exclude-module=tkinter ^
    main.py
```

#### 步骤3：复制资源文件

```batch
mkdir dist\AdobeLauncher\resources\icons
copy resources\icons\*.ico dist\AdobeLauncher\resources\icons\
copy resources\icons\*.png dist\AdobeLauncher\resources\icons\
```

### 方式三：创建安装程序

#### 前提条件

1. 安装 [Inno Setup 6.x](https://jrsoftware.org/isinfo.php)
2. 完成上述打包步骤，确保 `dist\AdobeLauncher\` 目录存在

#### 编译安装程序

**方法一：使用Inno Setup GUI**

1. 打开 Inno Setup Compiler
2. 选择 `File` → `Open`，打开 `installer.iss`
3. 点击 `Build` → `Compile`
4. 等待编译完成
5. 安装程序将生成在 `dist\installer\` 目录

**方法二：使用命令行**

```batch
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

## 📁 输出文件

打包完成后，会生成以下文件：

```
dist/
├── AdobeLauncher/              # 标准版（需要安装）
│   ├── AdobeLauncher.exe       # 主程序
│   ├── resources/              # 资源文件
│   └── ...                     # 其他依赖文件
├── AdobeLauncher-Portable/     # 便携版
│   └── ...                     # 同上
└── installer/
    └── AdobeLauncher-Setup-1.0.0.exe  # 安装程序
```

## 🔧 高级配置

### 修改版本号

需要修改以下文件中的版本号：

1. `src/__init__.py` - Python包版本
2. `src/app.py` - 应用程序版本
3. `version.txt` - Windows文件版本
4. `installer.iss` - 安装程序版本
5. `setup.py` - PyPI包版本

### 自定义图标

替换以下文件：

- `resources/icons/icon.ico` - 应用程序图标
- `resources/icons/icon_*.png` - 各种尺寸的图标

### 添加额外依赖

编辑 `requirements.txt` 和 `AdobeLauncher.spec`：

```
# requirements.txt
PyQt6>=6.4.0
pywin32>=306
Pillow>=9.5.0
your-new-package>=1.0.0
```

```python
# AdobeLauncher.spec
hiddenimports=[
    ...
    'your_new_package',
],
```

## 🐛 常见问题

### 问题1：打包后程序无法启动

**可能原因：**
- 缺少必要的DLL文件
- 资源文件路径错误

**解决方法：**
```bash
# 检查依赖
pip list

# 重新打包
taskkill /f /im AdobeLauncher.exe 2>nul
rmdir /s /q build dist
pyinstaller AdobeLauncher.spec --clean
```

### 问题2：图标无法显示

**可能原因：**
- 图标文件未正确包含
- 图标格式不支持

**解决方法：**
```bash
# 确保图标文件存在
dir resources\icons\

# 使用正确的图标格式（.ico for Windows）
# 图标尺寸建议：16x16, 32x32, 48x48, 256x256
```

### 问题3：程序体积过大

**解决方法：**

1. 使用UPX压缩（已默认启用）
2. 排除不必要的模块：

```python
# AdobeLauncher.spec
excludes=[
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'tkinter',
    ...
],
```

3. 使用单文件模式（不推荐，启动较慢）：

```bash
pyinstaller --onefile main.py
```

### 问题4：杀毒软件误报

**解决方法：**

1. 使用代码签名证书签名可执行文件
2. 将程序添加到杀毒软件白名单
3. 向杀毒软件厂商提交误报申诉

## 📋 发布检查清单

在发布前，请确认以下事项：

- [ ] 版本号已更新
- [ ] 所有功能测试通过
- [ ] 在不同Windows版本上测试
- [ ] 安装程序能正常安装和卸载
- [ ] 便携版能正常运行
- [ ] README.md已更新
- [ ] CHANGELOG.md已更新
- [ ] 许可证文件已包含

## 🚀 持续集成

### GitHub Actions 示例

```yaml
# .github/workflows/build.yml
name: Build and Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pyinstaller
    
    - name: Build executable
      run: pyinstaller AdobeLauncher.spec --clean
    
    - name: Create installer
      uses: joncloud/makensis-action@v3
      with:
        script-file: installer.iss
    
    - name: Upload artifacts
      uses: actions/upload-artifact@v2
      with:
        name: AdobeLauncher
        path: dist/
```

## 📚 参考资源

- [PyInstaller文档](https://pyinstaller.readthedocs.io/)
- [Inno Setup文档](https://jrsoftware.org/ishelp/)
- [Windows应用程序打包指南](https://docs.microsoft.com/windows/msix/)

---

如有问题，请提交Issue或联系开发团队。