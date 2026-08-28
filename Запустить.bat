@echo off
REM Запуск приложения "Random Backrooms Level" на Windows.
REM Требуется установленный Python 3 (python.org). Pillow ставится автоматически.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -m pip install --quiet Pillow
    py random_backrooms_level.py
) else (
    python -m pip install --quiet Pillow
    python random_backrooms_level.py
)
pause
