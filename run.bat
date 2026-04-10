@echo off
chcp 65001 >nul
echo 正在启动 Adobe Launcher...
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请确保Python已安装并添加到PATH
    pause
    exit /b 1
)

:: 检查虚拟环境
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

:: 运行程序
python main.py

:: 暂停查看错误
if errorlevel 1 (
    echo.
    echo [错误] 程序运行出错
    pause
)