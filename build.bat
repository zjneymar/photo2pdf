@echo off
chcp 65001 >nul
echo ====================================
echo   Photo2PDF Packaging Script
echo ====================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Clean previous build
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__

echo Building executable...
echo.

REM Build command - use UTF-8 encoding
pyinstaller --onefile ^
    --name Photo2PDF ^
    --windowed ^
    --clean ^
    --hidden-import=PIL ^
    --hidden-import=img2pdf ^
    --hidden-import=PIL.Image ^
    --hidden-import=PIL.ImageDraw ^
    --hidden-import=PIL.ImageFont ^
    --collect-all img2pdf ^
    photo2pdf.py

echo.
echo ====================================
echo   Build Complete!
echo ====================================
echo.
if exist dist\Photo2PDF.exe (
    echo Executable: dist\Photo2PDF.exe
    echo.
    echo To fix Chinese font issue:
    echo 1. Copy msyh.ttc from C:\Windows\Fonts\ to dist\ folder
    echo 2. Or use icon.ico for custom icon
) else (
    echo Build failed! Check errors above.
)

pause
