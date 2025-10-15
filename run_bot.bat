@echo off
echo Activating virtual environment and starting bot...

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Start the bot
python metro_bot.py

pause
