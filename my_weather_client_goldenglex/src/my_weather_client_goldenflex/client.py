import os
import requests

API_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherError(Exception):
    """Базовое исключение для ошибок погодного клиента."""
    pass


def get_weather(city: str, api_key: str | None = None, units: str = "metric", lang: str = "ru") -> str:
    """
    Возвращает короткую строку с текущей погодой для города.

    :param city: Название города (например, "Moscow" или "Москва").
    :param api_key: Ключ OpenWeather. Если не указан, берётся из переменной окружения OPENWEATHER_API_KEY.
    :param units: Единицы измерения: "metric" (Цельсий), "imperial" (Фаренгейт), "standard" (Кельвин).
    :param lang: Язык описания погоды (например, "ru", "en").
    :return: Строка вида "Москва: +5°C, облачно".
    :raises WeatherError: Если город не найден, ключ не указан или произошла ошибка сети.
    """
    key = api_key or os.getenv("OPENWEATHER_API_KEY")
    if not key:
        raise WeatherError(
            "Не указан API-ключ. Передайте api_key или установите переменную окружения OPENWEATHER_API_KEY."
        )

    params = {
        "q": city,
        "appid": key,
        "units": units,
        "lang": lang,
    }

    try:
        response = requests.get(API_URL, params=params, timeout=10)
    except requests.RequestException as exc:
        raise WeatherError(f"Ошибка сети при запросе погоды: {exc}") from exc

    if response.status_code == 404:
        raise WeatherError(f"Город не найден: {city}")
    if response.status_code == 401:
        raise WeatherError("Неверный API-ключ OpenWeather.")
    if response.status_code != 200:
        raise WeatherError(f"OpenWeather вернул ошибку {response.status_code}: {response.text}")

    data = response.json()
    try:
        name = data["name"]
        temp = data["main"]["temp"]
        description = data["weather"][0]["description"]
    except (KeyError, IndexError) as exc:
        raise WeatherError("Неожиданный формат ответа от OpenWeather.") from exc

    # Округляем температуру и добавляем знак
    temp_rounded = round(temp)
    temp_str = f"+{temp_rounded}" if temp_rounded > 0 else str(temp_rounded)
    unit_symbol = "°C" if units == "metric" else ("°F" if units == "imperial" else "K")

    return f"{name}: {temp_str}{unit_symbol}, {description}"
