# Инструкция по запуску Metro Bot

## Проблемы и решения

### Проблема 1: ModuleNotFoundError
**Причина:** Виртуальное окружение не активировано

**Решение:**
```bash
# В PowerShell
.venv\Scripts\Activate.ps1
python metro_bot.py

# Или используйте готовый скрипт
python start_bot.py
```

### Проблема 2: UnicodeEncodeError
**Причина:** Проблемы с кодировкой в Windows консоли

**Решение:** ✅ ИСПРАВЛЕНО - убраны все эмодзи и Unicode символы

### Проблема 3: PyCharm не видит зависимости
**Причина:** PyCharm использует системный Python вместо виртуального окружения

**Решение:**
1. File → Settings → Project → Python Interpreter
2. Выберите интерпретатор из `.venv\Scripts\python.exe`
3. Или создайте новый проект в папке с ботом

## Способы запуска

### Способ 1: PowerShell (рекомендуется)
```powershell
.venv\Scripts\Activate.ps1
python metro_bot.py
```

### Способ 2: Batch файл
```cmd
run_bot.bat
```

### Способ 3: Python скрипт
```bash
python start_bot.py
```

### Способ 4: PyCharm
1. Откройте проект в PyCharm
2. Настройте интерпретатор на `.venv\Scripts\python.exe`
3. Запустите `metro_bot.py`

## Проверка работы

1. Бот должен вывести: "START: Starting Telegram bot..."
2. В Telegram найдите вашего бота по токену
3. Отправьте `/start`
4. Выберите город: `/Moscow`
5. Используйте `/station` для поиска

## Команды бота

- `/start` - Начать работу
- `/help` - Справка
- `/Moscow` - Москва
- `/Petersburg` - Санкт-Петербург
- `/Ekaterinburg` - Екатеринбург
- `/Kazan` - Казань
- `/Nizhny` - Нижний Новгород
- `/Novosibirsk` - Новосибирск
- `/Samara` - Самара
- `/station` - Поиск станций

## Устранение неполадок

### Если бот не отвечает
1. Проверьте токены в `.env`
2. Убедитесь, что бот не запущен в другом месте
3. Перезапустите бота

### Если ошибки кодировки
1. Используйте PowerShell вместо cmd
2. Установите кодировку UTF-8 в консоли
3. Используйте `python start_bot.py`
