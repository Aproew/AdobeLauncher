@echo off
chcp 65001 >nul
echo ==========================================
echo    Adobe Launcher 安装程序构建脚本
echo ==========================================
echo.

REM 设置 Inno Setup 路径
set INNO_SETUP_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe

REM 检查 Inno Setup 是否存在
if not exist "%INNO_SETUP_PATH%" (
    echo [错误] 未找到 Inno Setup！
    echo.
    echo 请先安装 Inno Setup 6.x：
    echo   https://jrsoftware.org/isdl.php
    echo.
    echo 安装后如果路径不同，请修改本脚本中的 INNO_SETUP_PATH 变量
    pause
    exit /b 1
)

echo [1/3] 检查 dist 目录...
if not exist "dist\AdobeLauncher\AdobeLauncher.exe" (
    echo [错误] 未找到打包好的程序！
    echo.
    echo 请先运行 build.bat 打包程序：
    echo   build.bat
    echo.
    pause
    exit /b 1
)
echo   [OK] 找到程序文件
echo.

echo [2/3] 创建安装程序输出目录...
if not exist "dist\installer" mkdir "dist\installer"
echo   [OK] 输出目录: dist\installer
echo.

echo [3/3] 编译安装程序...
echo   使用 Inno Setup: %INNO_SETUP_PATH%
echo.
"%INNO_SETUP_PATH%" installer.iss

if errorlevel 1 (
    echo.
    echo [错误] 编译失败！
    pause
    exit /b 1
)

echo.
echo ==========================================
echo    安装程序构建成功！
echo ==========================================
echo.
echo 输出文件:
for %%f in ("dist\installer\AdobeLauncher-Setup-*.exe") do (
    echo   %%~nxf
)
echo.
echo 完整路径: %CD%\dist\installer\
echo.
pause
