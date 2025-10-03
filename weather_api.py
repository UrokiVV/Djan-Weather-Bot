"""
Модуль для работы с OpenWeatherMap API
"""
import aiohttp
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv
from utils import safe_print, configure_console_encoding

# Загружаем переменные окружения
load_dotenv()

# Настраиваем кодировку консоли
configure_console_encoding()


class WeatherAPI:
    """Класс для работы с OpenWeatherMap API"""
    
    def __init__(self):
        self.api_key = os.getenv('API_KEY')
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        
        if not self.api_key:
            raise ValueError("API_KEY не найден в переменных окружения")
    
    async def get_weather(self, city: str) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о погоде для указанного города
        
        Args:
            city: Название города
            
        Returns:
            Словарь с данными о погоде или None в случае ошибки
        """
        params = {
            'q': city,
            'appid': self.api_key,
            'units': 'metric',
            'lang': 'ru',
            'country': 'RU'
        }
        
        safe_print(f"Weather request for city: {city}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        temp = data['main']['temp']
                        description = data['weather'][0]['description']
                        safe_print(f"Successful server response for {city}: temperature {temp}°C, weather: {description}")
                        return data
                    else:
                        error_data = await response.json()
                        error_message = error_data.get('message', 'Unknown error')
                        safe_print(f"API Error (code {response.status}): {error_message}")
                        return None
                        
        except aiohttp.ClientError as e:
            safe_print(f"Network connection error: {e}")
            return None
        except Exception as e:
            safe_print(f"Unexpected error during weather request: {e}")
            return None
    
    def format_weather_response(self, weather_data: Dict[str, Any]) -> str:
        """
        Форматирует данные о погоде в читаемый вид
        
        Args:
            weather_data: Данные о погоде от API
            
        Returns:
            Отформатированная строка с информацией о погоде
        """
        try:
            name = weather_data['name']
            temp = weather_data['main']['temp']
            feels_like = weather_data['main']['feels_like']
            description = weather_data['weather'][0]['description']
            wind_speed = weather_data['wind']['speed']
            pressure = weather_data['main']['pressure']
            humidity = weather_data['main']['humidity']
            
            # Получаем текущую дату
            current_date = datetime.now().strftime("%d.%m.%Y")
            
            # Конвертируем давление из гПа в мм рт. ст.
            pressure_mmhg = round(pressure * 0.750062)
            
            # Форматируем температуру с знаком
            temp_str = f"+{int(temp)}°C" if temp >= 0 else f"{int(temp)}°C"
            feels_like_str = f"+{int(feels_like)}°C" if feels_like >= 0 else f"{int(feels_like)}°C"
            
            response = (
                f"{name}, {current_date}: Температура {temp_str}, "
                f"ощущается как {feels_like_str}. {description.capitalize()}. "
                f"Ветер {wind_speed} м/с. "
                f"Атмосферное давление {pressure_mmhg} мм рт. ст. "
                f"Относительная влажность воздуха {humidity}%."
            )
            
            return response
            
        except KeyError as e:
            safe_print(f"Error formatting response: missing key {e}")
            return "Error processing weather data"
        except Exception as e:
            safe_print(f"Unexpected error during formatting: {e}")
            return "Error formatting response"


# Пример использования (для тестирования)
async def test_weather_api():
    """Функция для тестирования WeatherAPI"""
    weather_api = WeatherAPI()
    
    test_cities = ["Москва", "Минск", "Пекин", "Тегеран"]
    
    for city in test_cities:
        weather_data = await weather_api.get_weather(city)
        if weather_data:
            formatted_response = weather_api.format_weather_response(weather_data)
            print(f"\n{formatted_response}")
        else:
            print(f"\nНе удалось получить данные о погоде для {city}")


if __name__ == "__main__":
    # Запуск тестирования (только если файл запущен напрямую)
    asyncio.run(test_weather_api())
