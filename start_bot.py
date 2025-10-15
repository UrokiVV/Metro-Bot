#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Простой скрипт для запуска бота без проблем с кодировкой
"""

import os
import sys
import subprocess

def main():
    print("Starting Metro Bot...")
    
    # Проверяем наличие .env файла
    if not os.path.exists('.env'):
        print("ERROR: .env file not found!")
        print("Please create .env file with BOT_TOKEN and METRO_API_KEY")
        return
    
    # Проверяем виртуальное окружение
    if not os.path.exists('.venv'):
        print("ERROR: Virtual environment not found!")
        print("Please run: python -m venv .venv")
        return
    
    # Активируем виртуальное окружение и запускаем бота
    if sys.platform == "win32":
        activate_script = ".venv\\Scripts\\activate.bat"
        python_exe = ".venv\\Scripts\\python.exe"
    else:
        activate_script = ".venv/bin/activate"
        python_exe = ".venv/bin/python"
    
    try:
        # Запускаем бота
        subprocess.run([python_exe, "metro_bot.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running bot: {e}")
    except KeyboardInterrupt:
        print("\nBot stopped by user")

if __name__ == "__main__":
    main()
