@echo off
REM Put this file, yt_dlp_gui.py and yt-dlp.exe in the same folder, then double-click.
cd /d "%~dp0"

if not exist yt-dlp.exe (
    echo yt-dlp.exe not found in this folder.
    pause
    exit /b 1
)

python -m pip install --upgrade pyinstaller
if errorlevel 1 (
    echo Could not install PyInstaller. Is Python installed and on PATH?
    pause
    exit /b 1
)

python -m PyInstaller --onefile --windowed --name "YT-DLP Downloader" --add-binary "yt-dlp.exe;." yt_dlp_gui.py
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Done! Your app is at: dist\YT-DLP Downloader.exe
pause
