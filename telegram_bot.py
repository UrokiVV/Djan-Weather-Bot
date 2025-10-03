"""
Модуль для Telegram бота погоды
"""
import asyncio
import os
from typing import Dict, Set
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv
from utils import safe_print, configure_console_encoding

from weather_api import WeatherAPI

# Загружаем переменные окружения
load_dotenv()

# Настраиваем кодировку консоли
configure_console_encoding()


class TelegramWeatherBot:
    """Класс для Telegram бота получения информации о погоде"""
    
    def __init__(self):
        self.bot_token = os.getenv('BOT_TOKEN')
        
        if not self.bot_token:
            raise ValueError("BOT_TOKEN не найден в переменных окружения")
        
        self.bot = Bot(token=self.bot_token)
        self.dp = Dispatcher()
        self.weather_api = WeatherAPI()
        
        # Словарь соответствия команд и городов
        self.city_commands = {
            'inf_Moskva': 'Москва',
            'inf_Minsk': 'Минск', 
            'inf_Pekin': 'Пекин',
            'inf_Tegeran': 'Тегеран'
        }
        
        # Множество пользователей, ожидающих ввода города
        self.waiting_for_city: Set[int] = set()
        
        # Регистрируем обработчики команд
        self._register_handlers()
    
    def _register_handlers(self):
        """Регистрирует обработчики команд бота"""
        
        # Обработчик команды /start
        @self.dp.message(Command("start"))
        async def start_handler(message: Message):
            await self.handle_start(message)
        
        # Обработчик команды /help
        @self.dp.message(Command("help"))
        async def help_handler(message: Message):
            await self.handle_help(message)
        
        # Обработчик команды /gorod
        @self.dp.message(Command("gorod"))
        async def gorod_handler(message: Message):
            await self.handle_gorod_command(message)
        
        # Обработчики команд погоды
        @self.dp.message(Command("inf_Moskva"))
        async def moskva_handler(message: Message):
            await self.handle_weather_command(message, "inf_Moskva")
        
        @self.dp.message(Command("inf_Minsk"))
        async def minsk_handler(message: Message):
            await self.handle_weather_command(message, "inf_Minsk")
        
        @self.dp.message(Command("inf_Pekin"))
        async def pekin_handler(message: Message):
            await self.handle_weather_command(message, "inf_Pekin")
        
        @self.dp.message(Command("inf_Tegeran"))
        async def tegeran_handler(message: Message):
            await self.handle_weather_command(message, "inf_Tegeran")
        
        # Обработчик текстовых сообщений (для ввода названия города)
        @self.dp.message()
        async def text_handler(message: Message):
            await self.handle_text_message(message)
    
    async def handle_start(self, message: Message):
        """
        Обработчик команды /start
        
        Args:
            message: Сообщение от пользователя
        """
        safe_print(f"New user request: /start command from {message.from_user.username or message.from_user.id}")
        
        welcome_text = (
            "🌤 Добро пожаловать в бот прогноза погоды!\n\n"
            "Я могу предоставить информацию о текущей погоде:\n\n"
            "🏙 Для конкретных городов:\n"
            "/inf_Moskva - Погода в Москве\n"
            "/inf_Minsk - Погода в Минске\n"
            "/inf_Pekin - Погода в Пекине\n"
            "/inf_Tegeran - Погода в Тегеране\n\n"
            "🌍 Для любого города:\n"
            "/gorod - Введите название любого города\n\n"
            "Используйте /help для получения справки по командам."
        )
        
        try:
            await message.answer(welcome_text)
        except Exception as e:
            safe_print(f"Error sending welcome message: {e}")
    
    async def handle_help(self, message: Message):
        """
        Обработчик команды /help
        
        Args:
            message: Сообщение от пользователя
        """
        safe_print(f"New user request: /help command from {message.from_user.username or message.from_user.id}")
        
        help_text = (
            "📋 Доступные команды:\n\n"
            "🌤 Команды для получения погоды:\n"
            "/inf_Moskva - Текущая погода в Москве\n"
            "/inf_Minsk - Текущая погода в Минске\n"
            "/inf_Pekin - Текущая погода в Пекине\n"
            "/inf_Tegeran - Текущая погода в Тегеране\n"
            "/gorod - Погода в любом городе (введите название)\n\n"
            "ℹ️ Служебные команды:\n"
            "/start - Начать работу с ботом\n"
            "/help - Показать эту справку\n\n"
            "Просто выберите нужную команду, и я предоставлю актуальную информацию о погоде!"
        )
        
        try:
            await message.answer(help_text)
        except Exception as e:
            safe_print(f"Error sending help message: {e}")
    
    async def handle_weather_command(self, message: Message, command: str):
        """
        Обработчик команд погоды
        
        Args:
            message: Сообщение от пользователя
            command: Название команды (без /)
        """
        user_info = message.from_user.username or message.from_user.id
        safe_print(f"New user request: /{command} command from {user_info}")
        
        if command not in self.city_commands:
            await message.answer("❌ Неизвестная команда. Используйте /help для просмотра доступных команд.")
            return
        
        city = self.city_commands[command]
        safe_print(f"City for request: {city}")
        
        try:
            # Отправляем сообщение о том, что запрос обрабатывается
            processing_message = await message.answer("⏳ Получаю информацию о погоде...")
            
            # Получаем данные о погоде
            weather_data = await self.weather_api.get_weather(city)
            
            if weather_data:
                # Форматируем ответ
                formatted_response = self.weather_api.format_weather_response(weather_data)
                
                # Добавляем эмодзи для лучшего восприятия
                weather_response = f"🌤 {formatted_response}"
                
                # Удаляем сообщение о загрузке и отправляем результат
                await processing_message.delete()
                await message.answer(weather_response)
                
            else:
                await processing_message.delete()
                error_message = (
                    f"❌ Не удалось получить информацию о погоде в городе {city}.\n"
                    "Попробуйте позже или выберите другой город."
                )
                await message.answer(error_message)
                
        except Exception as e:
            safe_print(f"Error processing /{command} command: {e}")
            error_message = (
                "❌ Произошла ошибка при получении данных о погоде.\n"
                "Попробуйте позже."
            )
            try:
                await message.answer(error_message)
            except Exception as send_error:
                safe_print(f"Error sending error message: {send_error}")
    
    async def handle_gorod_command(self, message: Message):
        """
        Обработчик команды /gorod
        
        Args:
            message: Сообщение от пользователя
        """
        user_info = message.from_user.username or message.from_user.id
        user_id = message.from_user.id
        
        safe_print(f"New user request: /gorod command from {user_info}")
        
        # Добавляем пользователя в список ожидающих ввода города
        self.waiting_for_city.add(user_id)
        
        try:
            await message.answer("🌍 Введите название города:")
        except Exception as e:
            safe_print(f"Error sending gorod prompt: {e}")
            # Убираем пользователя из списка ожидания в случае ошибки
            self.waiting_for_city.discard(user_id)
    
    async def handle_text_message(self, message: Message):
        """
        Обработчик текстовых сообщений (для ввода названия города)
        
        Args:
            message: Сообщение от пользователя
        """
        user_id = message.from_user.id
        user_info = message.from_user.username or message.from_user.id
        
        # Проверяем, ожидает ли пользователь ввод города
        if user_id in self.waiting_for_city:
            # Убираем пользователя из списка ожидания
            self.waiting_for_city.discard(user_id)
            
            city_name = message.text.strip()
            safe_print(f"User {user_info} entered city: {city_name}")
            
            try:
                # Отправляем сообщение о том, что запрос обрабатывается
                processing_message = await message.answer("⏳ Получаю информацию о погоде...")
                
                # Получаем данные о погоде
                weather_data = await self.weather_api.get_weather(city_name)
                
                if weather_data:
                    # Форматируем ответ
                    formatted_response = self.weather_api.format_weather_response(weather_data)
                    
                    # Добавляем эмодзи для лучшего восприятия
                    weather_response = f"🌤 {formatted_response}"
                    
                    # Удаляем сообщение о загрузке и отправляем результат
                    await processing_message.delete()
                    await message.answer(weather_response)
                    
                else:
                    await processing_message.delete()
                    error_message = (
                        f"❌ Не удалось получить информацию о погоде в городе {city_name}.\n"
                        "Проверьте правильность написания названия города или попробуйте позже."
                    )
                    await message.answer(error_message)
                    
            except Exception as e:
                safe_print(f"Error processing city request for {city_name}: {e}")
                error_message = (
                    "❌ Произошла ошибка при получении данных о погоде.\n"
                    "Попробуйте позже."
                )
                try:
                    await message.answer(error_message)
                except Exception as send_error:
                    safe_print(f"Error sending error message: {send_error}")
        else:
            # Пользователь отправил текст, но не в контексте команды /gorod
            await message.answer(
                "❓ Я не понимаю это сообщение.\n"
                "Используйте /help для просмотра доступных команд."
            )
    
    async def start_polling(self):
        """Запускает бота в режиме polling"""
        safe_print("Telegram bot started and ready to work!")
        safe_print("Waiting for messages from users...")
        
        try:
            await self.dp.start_polling(self.bot)
        except Exception as e:
            safe_print(f"Error starting bot: {e}")
        finally:
            await self.bot.session.close()
    
    async def stop(self):
        """Останавливает бота"""
        safe_print("Stopping bot...")
        await self.bot.session.close()


# Пример использования (для тестирования)
async def main():
    """Главная функция для запуска бота"""
    try:
        bot = TelegramWeatherBot()
        await bot.start_polling()
    except ValueError as e:
        safe_print(f"Configuration error: {e}")
        safe_print("Make sure .env file contains BOT_TOKEN and API_KEY")
    except KeyboardInterrupt:
        safe_print("\nStop signal received")
    except Exception as e:
        safe_print(f"Unexpected error: {e}")


if __name__ == "__main__":
    # Запуск бота (только если файл запущен напрямую)
    asyncio.run(main())
