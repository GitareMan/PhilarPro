import os
import platform
import subprocess
import sys

# --- НАЛАШТУВАННЯ ---
APP_NAME = "PhilarPro"
MAIN_SCRIPT = "main.py"
ICON_PNG = "icon.png"  # Для вікна Tkinter
ICON_OS = "icon.ico"  # Для Windows (повинен бути .ico)
if platform.system() == "Darwin":
    ICON_OS = "icon.icns"  # Для macOS (якщо є .icns)


def build():
    # Визначаємо роздільник для --add-data залежно від ОС
    separator = ";" if platform.system() == "Windows" else ":"

    # Базова команда
    cmd = [
        "pyinstaller",
        "--noconsole",
        "--onefile",
        f"--name={APP_NAME}",
        f"--add-data={ICON_PNG}{separator}.",  # Додаємо PNG іконку всередину
        "--clean"
    ]

    # Додаємо іконку для файлу, якщо вона існує
    if os.path.exists(ICON_OS):
        cmd.append(f"--icon={ICON_OS}")
    else:
        print(f"⚠️ Попередження: Файл іконки {ICON_OS} не знайдено. Збірка буде зі стандартною іконкою.")

    # Додаємо головний скрипт
    cmd.append(MAIN_SCRIPT)

    print(f"🚀 Починаємо збірку для {platform.system()}...")
    print(f"Команда: {' '.join(cmd)}")

    try:
        subprocess.check_call(cmd)
        print("\n✅ Збірка завершена успішно! Шукай готовий файл у папці 'dist'.")
    except subprocess.CalledProcessError:
        print("\n❌ Помилка під час збірки. Перевір, чи встановлений pyinstaller (pip install pyinstaller).")


if __name__ == "__main__":
    build()