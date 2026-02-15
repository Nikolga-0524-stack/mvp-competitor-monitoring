# build.py
"""
Сборка десктопного приложения в .exe файл через PyInstaller
"""
import PyInstaller.__main__
import os

# Определяем путь к иконке (опционально)
icon_path = "icon.ico" if os.path.exists("icon.ico") else None

# Аргументы для PyInstaller
args = [
    "main.py",
    "--name=CompetitionMonitor",
    "--onefile",
    "--windowed",  # Без консоли в фоне
    "--hidden-import=PyQt6.QtXml",
    "--hidden-import=PyQt6.QtSvg",
    "--add-data", "data;data",  # Копируем папку данных
]

if icon_path:
    args.extend(["--icon", icon_path])

# Запускаем сборку
PyInstaller.__main__.run(args)

print("\n✅ Сборка завершена!")
print("📁 Ищите готовый файл в папке: dist/CompetitionMonitor.exe")