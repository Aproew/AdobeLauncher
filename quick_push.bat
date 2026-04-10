@echo off
chcp 65001 >nul
echo ==========================================
echo    Adobe Launcher - 快速推送到 GitHub
echo ==========================================
echo.

cd /d "E:\Code\projects\AdobeLauncher"

echo 检查远程仓库...
git remote -v
echo.

echo 推送中...
git push -u origin main

if errorlevel 1 (
    echo.
    echo [错误] 推送失败！
    echo.
    echo 请检查：
    echo   1. 是否已在 GitHub 创建仓库
    echo   2. 网络连接是否正常
    echo   3. 是否需要登录（使用 Personal Access Token）
    echo.
    echo 详细指南请查看：GITHUB_PUSH_GUIDE.md
    pause
    exit /b 1
)

echo.
echo ==========================================
echo    推送成功！
echo ==========================================
echo.
echo 仓库地址: https://github.com/Aproew/AdobeLauncher
echo.
pause
