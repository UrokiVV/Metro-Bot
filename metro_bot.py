"""
Telegram Bot для поиска станций метро
Использует Dadata API для получения информации о станциях метро
"""

import asyncio
import os
import sys
import logging
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from dadata import Dadata

# Загружаем переменные окружения
load_dotenv()

# Флаг для управления выводом в консоль
FL_LOG = False  # Установите True для включения подробного логирования

# Настройка безопасного для UTF-8 логирования и вывода
def _configure_utf8_logging() -> None:
    # Перенастраиваем stdout/stderr на UTF-8, если возможно (важно для Windows консоли)
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        # Безопасный фолбэк, просто игнорируем, если окружение не поддерживает
        pass

    # Базовая настройка логирования
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    
    # Отключаем лишние логи от внешних библиотек
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    logging.getLogger("aiogram.dispatcher").setLevel(logging.WARNING)


_configure_utf8_logging()
logger = logging.getLogger("metro_bot")

# Список поддерживаемых городов
SUPPORTED_CITIES = [
    "Москва", 
    "Санкт-Петербург", 
    "Екатеринбург", 
    "Казань", 
    "Нижний Новгород", 
    "Новосибирск", 
    "Самара"
]

# Словарь для хранения выбранного города для каждого пользователя
user_cities = {}

# Словарь для конвертации hex цветов в русские названия
COLOR_NAMES = {
    '009A49': 'зелёный',
    'EA7125': 'оранжевый', 
    '1EBCEF': 'голубой',
    'F07E24': 'оранжевый',
    'FF6B35': 'красно-оранжевый',
    '00A651': 'зелёный',
    'FFD700': 'золотой',
    '8B4513': 'коричневый',
    'FF1493': 'розовый',
    '4B0082': 'фиолетовый',
    'FF0000': 'красный',
    '0000FF': 'синий',
    'FFFF00': 'жёлтый',
    '800080': 'фиолетовый',
    '00FF00': 'зелёный',
    'FFA500': 'оранжевый',
    'FFC0CB': 'розовый',
    'A52A2A': 'коричневый',
    '808080': 'серый',
    '000000': 'чёрный',
    'FFFFFF': 'белый',
    # Новые цвета метро
    '702785': 'тёмно-фиолетовый',
    'D6083B': 'тёмно-красный',
    '0078C9': 'синий',
    '0072BA': 'синий',
    'FFCD1C': 'жёлтый',
    'E42313': 'красный',
    '943E90': 'фиолетовый',
    'F9BCD1': 'светло-розовый',
    'FF009F': 'ярко-розовый',
    '00CC66': 'зелёный',
    'EA5B04': 'оранжевый',
    'ADACAC': 'серый',
    'CC0066': 'тёмно-розовый',
    'BAC8E8': 'светло-голубой',
    'CD0505': 'красный',
    '0A6F20': 'тёмно-зелёный',
    'D80707': 'красный',
    '0071BC': 'синий',
    '006DA8': 'синий'
}


def get_color_name(hex_color: str) -> str:
    """
    Конвертирует hex цвет в русское название
    
    Args:
        hex_color: Hex код цвета (например, '009A49')
        
    Returns:
        Русское название цвета или исходный hex код
    """
    if not hex_color:
        return ""
    
    # Убираем # если есть
    hex_color = hex_color.lstrip('#').upper()
    
    # Ищем точное совпадение
    if hex_color in COLOR_NAMES:
        return COLOR_NAMES[hex_color]
    
    # Если точного совпадения нет, возвращаем hex код
    return f"#{hex_color.lower()}"


class MetroAPI:
    """Класс для работы с Dadata API"""
    
    def __init__(self, api_key: str):
        self.dadata = Dadata(api_key)
    
    async def search_metro_station(self, query: str, city: str) -> List[Dict[str, Any]]:
        """
        Поиск станций метро в указанном городе
        
        Args:
            query: Поисковый запрос (название станции или его часть)
            city: Название города
            
        Returns:
            Список найденных станций
        """
        try:
            if FL_LOG:
                logger.info(f"Searching metro station: '{query}' in city: '{city}'")
            
            # Фильтр для поиска в конкретном городе
            filters = [{"city": city}]
            
            # Выполняем запрос к Dadata API
            result = self.dadata.suggest("metro", query, filters=filters)
            
            if FL_LOG:
                logger.info(f"Found stations: {len(result) if result else 0}")
                if result:
                    for station in result:
                        logger.info(f"Station: {station['data']['name']}, Line: {station['data']['line_name']}")
            
            return result or []
            
        except Exception as e:
            logger.exception(f"Error searching station: {e}")
            raise


class MetroBot:
    """Основной класс Telegram бота"""
    
    def __init__(self, bot_token: str, metro_api_key: str):
        self.bot = Bot(token=bot_token)
        self.dp = Dispatcher()
        self.metro_api = MetroAPI(metro_api_key)
        self._register_handlers()
    
    def _register_handlers(self):
        """Регистрация обработчиков команд и сообщений"""
        
        @self.dp.message(CommandStart())
        async def start_handler(message: Message):
            """Обработчик команды /start"""
            await message.answer(
                "METRO BOT: Добро пожаловать в бот поиска станций метро!\n\n"
                "Выберите город, в котором хотите искать станции метро:\n"
                "/Moscow - Москва\n"
                "/Petersburg - Санкт-Петербург\n"
                "/Ekaterinburg - Екатеринбург\n"
                "/Kazan - Казань\n"
                "/Nizhny - Нижний Новгород\n"
                "/Novosibirsk - Новосибирск\n"
                "/Samara - Самара\n\n"
                "После выбора города просто напишите название станции для поиска.\n"
                "Или используйте /help для получения справки."
            )
        
        @self.dp.message(Command("help"))
        async def help_handler(message: Message):
            """Обработчик команды /help"""
            await message.answer(
                "HELP: Справка по использованию бота:\n\n"
                "1. Сначала выберите город командой:\n"
                "   /Moscow - для Москвы\n"
                "   /Petersburg - для Санкт-Петербурга\n"
                "   /Ekaterinburg - для Екатеринбурга\n"
                "   /Kazan - для Казани\n"
                "   /Nizhny - для Нижнего Новгорода\n"
                "   /Novosibirsk - для Новосибирска\n"
                "   /Samara - для Самары\n\n"
                "2. Затем просто напишите название станции метро\n"
                "   (можно указать только первые буквы)\n\n"
                "Примеры:\n"
                "- 'пл' найдет 'Площадь'\n"
                "- 'адм' найдет 'Адмиралтейская'\n"
                "- 'академическая' найдет 'Академическая'"
            )
        
        # Обработчики команд выбора города
        @self.dp.message(Command("Moscow"))
        async def moscow_handler(message: Message):
            await self._set_city(message, "Москва")
        
        @self.dp.message(Command("Petersburg"))
        async def spb_handler(message: Message):
            await self._set_city(message, "Санкт-Петербург")
        
        @self.dp.message(Command("Ekaterinburg"))
        async def ekaterinburg_handler(message: Message):
            await self._set_city(message, "Екатеринбург")
        
        @self.dp.message(Command("Kazan"))
        async def kazan_handler(message: Message):
            await self._set_city(message, "Казань")
        
        @self.dp.message(Command("Nizhny"))
        async def nizhny_novgorod_handler(message: Message):
            await self._set_city(message, "Нижний Новгород")
        
        @self.dp.message(Command("Novosibirsk"))
        async def novosibirsk_handler(message: Message):
            await self._set_city(message, "Новосибирск")
        
        @self.dp.message(Command("Samara"))
        async def samara_handler(message: Message):
            await self._set_city(message, "Самара")
        
        # Команда для поиска станций
        @self.dp.message(Command("station"))
        async def station_handler(message: Message):
            await self._handle_station_search(message)
        
        # Обработчик текстовых сообщений (поиск станций)
        @self.dp.message(F.text)
        async def text_handler(message: Message):
            await self._handle_station_search(message)
    
    async def _set_city(self, message: Message, city: str):
        """Установка выбранного города для пользователя"""
        user_id = message.from_user.id
        user_cities[user_id] = city
        
        if FL_LOG:
            logger.info(f"User {user_id} selected city: {city}")
        
        await message.answer(
            f"OK: Выбран город: {city}\n\n"
            "Теперь просто напишите название станции метро или его часть для поиска."
        )
    
    async def _handle_station_search(self, message: Message):
        """Обработка поиска станций метро"""
        user_id = message.from_user.id
        query = message.text.strip()
        
        if FL_LOG:
            logger.info(f"Processing request from user {user_id}: '{query}'")
        
        # Проверяем, выбран ли город
        if user_id not in user_cities:
            await message.answer(
                "ERROR: Сначала выберите город командой:\n"
                "/Moscow, /Petersburg, /Ekaterinburg, /Kazan, "
                "/Nizhny, /Novosibirsk, /Samara"
            )
            return
        
        city = user_cities[user_id]
        
        try:
            # Ищем станции метро
            stations = await self.metro_api.search_metro_station(query, city)
            
            if not stations:
                await message.answer(
                    f"NOT FOUND: Станции метро по запросу '{query}' в городе {city} не найдены.\n"
                    "Попробуйте изменить запрос или выбрать другой город."
                )
                return
            
            # Формируем ответ
            if len(stations) == 1:
                # Одна станция
                station = stations[0]['data']
                response = self._format_single_station(station)
            else:
                # Несколько станций
                response = self._format_multiple_stations(stations)
            
            await message.answer(response)
            
        except Exception as e:
            logger.exception(f"Error processing request from user {user_id}: {e}")
            await message.answer(
                "ERROR: Произошла ошибка при поиске станций. Попробуйте позже."
            )
    
    def _format_single_station(self, station: Dict[str, Any]) -> str:
        """Форматирование информации об одной станции"""
        # Получаем цвет линии
        line_color = station.get('color', '')
        color_name = get_color_name(line_color)
        color_text = f" ({color_name})" if color_name else ""
        
        response = (
            f"СТАНЦИЯ: {station['name']}\n"
            f"ЛИНИЯ: {station['line_id']}: {station['line_name']}{color_text}\n"
            f"КООРДИНАТЫ: {station['geo_lat']}, {station['geo_lon']}"
        )
        
        if station.get('is_closed'):
            response += "\nЗАКРЫТА: Станция закрыта"
        
        return response
    
    def _format_multiple_stations(self, stations: List[Dict[str, Any]]) -> str:
        """Форматирование информации о нескольких станциях"""
        response = f"НАЙДЕНО: Найдено станций: {len(stations)}\n\n"
        
        for i, station_data in enumerate(stations, 1):
            station = station_data['data']
            
            # Получаем цвет линии
            line_color = station.get('color', '')
            color_name = get_color_name(line_color)
            color_text = f" ({color_name})" if color_name else ""
            
            response += (
                f"{i}. СТАНЦИЯ: {station['name']}\n"
                f"   ЛИНИЯ: {station['line_id']}: {station['line_name']}{color_text}\n"
                f"   КООРДИНАТЫ: {station['geo_lat']}, {station['geo_lon']}"
            )
            
            if station.get('is_closed'):
                response += "\n   ЗАКРЫТА: Станция закрыта"
            
            response += "\n\n"
        
        return response.strip()
    
    async def start_polling(self):
        """Запуск бота"""
        logger.info("START: Starting Telegram bot...")
        await self.dp.start_polling(self.bot)


async def main():
    """Основная функция запуска бота"""
    # Получаем токены из переменных окружения
    bot_token = os.getenv('BOT_TOKEN')
    metro_api_key = os.getenv('METRO_API_KEY')
    
    # Проверяем наличие токенов
    if not bot_token:
        logger.error("ERROR: BOT_TOKEN not found in environment variables")
        return
    
    if not metro_api_key:
        logger.error("ERROR: METRO_API_KEY not found in environment variables")
        return
    
    logger.info("OK: Tokens loaded successfully")
    
    # Создаем и запускаем бота
    bot = MetroBot(bot_token, metro_api_key)
    await bot.start_polling()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("STOP: Bot stopped by user")
    except Exception as e:
        logger.exception(f"CRITICAL ERROR: Critical error: {e}")
