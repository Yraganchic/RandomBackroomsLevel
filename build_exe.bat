@echo off
REM ============================================================
REM Сборка автономного .exe (Windows) для Random Backrooms Level.
REM Готовый файл появится в папке dist\RandomBackroomsLevel.exe
REM ============================================================
cd /d "%~dp0"

echo [1/3] Установка зависимостей...
py -m pip install --upgrade pip
py -m pip install pyinstaller Pillow

echo [2/3] Сборка exe (уровни и картинки упаковываются внутрь)...
py -m PyInstaller --noconfirm --onefile --windowed ^
  --name RandomBackroomsLevel ^
  --add-data "levels.json;." ^
  --add-data "assets;assets" ^
  random_backrooms_level.py

echo [3/3] Готово! Файл: dist\RandomBackroomsLevel.exe
pause
