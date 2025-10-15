@echo off
echo Активация виртуального окружения и установка зависимостей...

REM Активация виртуального окружения
call .venv\Scripts\activate.bat

REM Установка зависимостей
pip install -r requirements.txt

echo.
echo Установка завершена!
echo.
echo Следующие шаги:
echo 1. Создайте файл .env в корне проекта
echo 2. Добавьте в .env ваши токены:
echo    BOT_TOKEN=your_telegram_bot_token_here
echo    METRO_API_KEY=your_dadata_api_key_here
echo 3. Запустите бота: python metro_bot.py
echo.
pause
