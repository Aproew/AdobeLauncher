@echo off
chcp 65001 >nul
echo ==========================================
echo    Adobe Launcher GitHub 推送脚本
echo ==========================================
echo.

REM ========================================
REM 配置区域 - 请修改以下变量
REM ========================================

REM GitHub 用户名（必填）
set GITHUB_USERNAME=Aproew

REM 仓库名称（通常与项目文件夹名相同）
set REPO_NAME=AdobeLauncher

REM 分支名称（默认为 main）
set BRANCH_NAME=main

REM ========================================
REM 检查配置
REM ========================================

if "%GITHUB_USERNAME%"=="YOUR_USERNAME" (
    echo [错误] 请先修改脚本中的 GITHUB_USERNAME 变量！
    echo.
    echo 请右键编辑本文件，将第9行的：
    echo   set GITHUB_USERNAME=YOUR_USERNAME
    echo 修改为：
    echo   set GITHUB_USERNAME=你的GitHub用户名
    echo.
    pause
    exit /b 1
)

echo GitHub 用户名: %GITHUB_USERNAME%
echo 仓库名称: %REPO_NAME%
echo 分支名称: %BRANCH_NAME%
echo.

REM ========================================
REM 进入项目目录
REM ========================================

cd /d "E:\Code\projects\AdobeLauncher"
if errorlevel 1 (
    echo [错误] 无法进入项目目录！
    pause
    exit /b 1
)

echo 当前目录: %CD%
echo.

REM ========================================
REM 检查 Git 仓库
REM ========================================

if not exist ".git" (
    echo [1/5] 初始化 Git 仓库...
    git init
    if errorlevel 1 (
        echo [错误] Git 初始化失败！
        pause
        exit /b 1
    )
    
    echo [2/5] 添加文件到暂存区...
    git add -A
    
    echo [3/5] 提交更改...
    git commit -m "Initial commit: Adobe Launcher v1.0.0"
    if errorlevel 1 (
        echo [错误] 提交失败！
        pause
        exit /b 1
    )
    
    echo [4/5] 重命名分支为 %BRANCH_NAME%...
    git branch -M %BRANCH_NAME%
) else (
    echo [1/5] Git 仓库已存在，跳过初始化
    
    REM 检查是否有未提交的更改
    git status --porcelain >nul 2>&1
    if not errorlevel 1 (
        for /f %%i in ('git status --porcelain ^| find /c /v ""') do set CHANGES=%%i
        if not "%CHANGES%"=="0" (
            echo.
            echo [提示] 检测到未提交的更改，是否提交？
            choice /C YN /M "是否提交更改"
            if errorlevel 2 (
                echo 跳过提交...
            ) else (
                echo [2/5] 添加更改...
                git add -A
                
                set /p COMMIT_MSG="请输入提交信息 (直接回车使用默认): "
                if "!COMMIT_MSG!"=="" set COMMIT_MSG="Update: %date% %time%"
                
                git commit -m "%COMMIT_MSG%"
            )
        )
    )
)

echo.

REM ========================================
REM 配置远程仓库
REM ========================================

echo [5/5] 配置远程仓库...

git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo   添加远程仓库 origin...
    git remote add origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git
    if errorlevel 1 (
        echo [错误] 添加远程仓库失败！
        pause
        exit /b 1
    )
) else (
    echo   更新远程仓库 URL...
    git remote set-url origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git
)

echo   远程仓库: https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git
echo.

REM ========================================
REM 推送到 GitHub
REM ========================================

echo ==========================================
echo    推送到 GitHub
echo ==========================================
echo.
echo 正在推送，请稍候...
echo.

git push -u origin %BRANCH_NAME%
if errorlevel 1 (
    echo.
    echo ==========================================
    echo    [错误] 推送失败！
    echo ==========================================
    echo.
    echo 可能的原因：
    echo   1. 未在 GitHub 上创建仓库
    echo   2. GitHub 用户名或仓库名不正确
    echo   3. 网络连接问题
    echo   4. 需要登录 GitHub 账号
    echo.
    echo 解决方法：
    echo   1. 访问 https://github.com/new 创建仓库
    echo      仓库名：%REPO_NAME%
    echo      选择 Public 或 Private
    echo      不要勾选 README、.gitignore 和 license
    echo.
    echo   2. 检查用户名是否正确：
    echo      当前设置：%GITHUB_USERNAME%
    echo.
    echo   3. 如果启用了双因素认证，请使用 Personal Access Token
    echo      访问：https://github.com/settings/tokens
    echo.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo    推送成功！
echo ==========================================
echo.
echo 仓库地址: https://github.com/%GITHUB_USERNAME%/%REPO_NAME%
echo.
echo 接下来可以：
echo   1. 访问上述链接查看仓库
echo   2. 在 GitHub 上创建 Release 发布版本
echo   3. 上传构建好的 .exe 文件到 Release
echo.

REM 显示远程仓库信息
git remote -v

echo.
pause
