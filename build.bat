@echo off
chcp 65001 >nul
echo ==========================================
echo    Adobe Launcher 构建脚本
echo ==========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请确保Python已安装并添加到PATH
    pause
    exit /b 1
)

echo [1/5] 清理旧文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
echo 完成!
echo.

echo [2/5] 安装依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo 完成!
echo.

echo [3/5] 打包EXE...
pyinstaller AdobeLauncher.spec --clean
if errorlevel 1 (
    echo [错误] 打包失败
    pause
    exit /b 1
)
echo 完成!
echo.

echo [4/5] 复制资源文件...
if not exist dist\AdobeLauncher\resources\icons mkdir dist\AdobeLauncher\resources\icons
copy resources\icons\*.ico dist\AdobeLauncher\resources\icons\
copy resources\icons\*.png dist\AdobeLauncher\resources\icons\
echo 完成!
echo.

echo [5/5] 创建便携版...
if exist dist\AdobeLauncher-Portable rmdir /s /q dist\AdobeLauncher-Portable
xcopy /e /i /q dist\AdobeLauncher dist\AdobeLauncher-Portable
echo 完成!
echo.

echo ==========================================
echo    构建完成!
echo ==========================================
echo.
echo 输出文件:
echo   - dist\AdobeLauncher\         (标准版)
echo   - dist\AdobeLauncher-Portable\ (便携版)
echo.
echo 下一步:
echo   1. 测试程序: dist\AdobeLauncher\AdobeLauncher.exe
echo   2. 使用Inno Setup编译 installer.iss 创建安装程序
echo.
pause