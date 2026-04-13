@echo off
chcp 65001 >nul

echo ==========================================
echo    Adobe Launcher Build Script
echo ==========================================

echo [1/5] Cleaning old artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo [2/5] Installing runtime dependencies...
pip install -r requirements.txt
if errorlevel 1 exit /b 1

echo [3/5] Installing build dependencies...
pip install -r requirements-dev.txt
if errorlevel 1 exit /b 1

echo [4/5] Building executable with PyInstaller...
pyinstaller AdobeLauncher.spec --clean
if errorlevel 1 exit /b 1

echo [5/5] Creating portable package...
if exist dist\AdobeLauncher-Portable rmdir /s /q dist\AdobeLauncher-Portable
xcopy /e /i /q dist\AdobeLauncher dist\AdobeLauncher-Portable

echo Build complete.
