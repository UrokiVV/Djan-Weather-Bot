"""
Главный файл для запуска Telegram бота погоды
"""
import asyncio
import sys
from telegram_bot import TelegramWeatherBot
from utils import safe_print, configure_console_encoding

# Настраиваем кодировку консоли
configure_console_encoding()


async def main():
    """
    Главная функция приложения
    """
    safe_print("=" * 50)
    safe_print("TELEGRAM WEATHER BOT")
    safe_print("=" * 50)
    safe_print("Initializing bot...")
    
    try:
        # Создаем экземпляр бота
        weather_bot = TelegramWeatherBot()
        
        safe_print("Bot successfully initialized")
        safe_print("Starting bot...")
        
        # Запускаем бота
        await weather_bot.start_polling()
        
    except ValueError as e:
        safe_print(f"Configuration error: {e}")
        safe_print("\nSetup instructions:")
        safe_print("1. Create .env file in project root folder")
        safe_print("2. Add the following lines:")
        safe_print("   BOT_TOKEN=your_telegram_bot_token")
        safe_print("   API_KEY=your_openweathermap_key")
        safe_print("\nWhere to get tokens:")
        safe_print("   • BOT_TOKEN: @BotFather in Telegram")
        safe_print("   • API_KEY: https://openweathermap.org/api")
        return 1
        
    except KeyboardInterrupt:
        safe_print("\nStop signal received (Ctrl+C)")
        safe_print("Shutting down bot...")
        return 0
        
    except Exception as e:
        safe_print(f"Unexpected error: {e}")
        safe_print("Check internet connection and token validity")
        return 1


if __name__ == "__main__":
    # Запуск приложения
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        safe_print("\nGoodbye!")
        sys.exit(0)
