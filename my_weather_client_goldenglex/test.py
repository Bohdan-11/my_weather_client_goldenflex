"""
Локальная проверка пакета weather-one-liner.

Запуск:
    python test.py

Скрипт не требует реального ключа OpenWeather:
- сценарий 1 подменяет requests.get заглушкой;
- сценарии 2 и 3 проверяют обработку ошибок.
"""

import sys
from pathlib import Path

# Чтобы Python нашёл пакет в src/ без установки
sys.path.insert(0, str(Path(__file__).parent / "src"))

from my_weather_client_goldenflex import get_weather, WeatherError


class FakeResponse:
    """Минимальная заглушка ответа requests."""
    def __init__(self, status_code: int, json_data: dict | None = None, text: str = ""):
        self.status_code = status_code
        self._json = json_data or {}
        self.text = text

    def json(self):
        return self._json


def test_success_with_mock():
    """Успешный ответ: подменяем requests.get."""
    import my_weather_client_goldenflex.client as client_module

    fake = FakeResponse(
        status_code=200,
        json_data={
            "name": "Moscow",
            "main": {"temp": 5.4},
            "weather": [{"description": "облачно"}],
        },
    )

    original_get = client_module.requests.get
    client_module.requests.get = lambda *a, **kw: fake
    try:
        result = get_weather("Moscow", api_key="dummy-key")
        print("✅ Успешный сценарий:", result)
        assert result == "Moscow: +5°C, облачно", f"Неожиданный результат: {result}"
    finally:
        client_module.requests.get = original_get


def test_missing_api_key():
    """Без ключа должно быть WeatherError."""
    import os
    old = os.environ.pop("OPENWEATHER_API_KEY", None)
    try:
        try:
            get_weather("Moscow")
        except WeatherError as exc:
            print("✅ Ошибка без ключа:", exc)
        else:
            raise AssertionError("Ожидалась WeatherError, но её не было")
    finally:
        if old is not None:
            os.environ["OPENWEATHER_API_KEY"] = old


def test_city_not_found():
    """404 от API должно превращаться в WeatherError."""
    import my_weather_client_goldenflex.client as client_module

    fake = FakeResponse(status_code=404)
    original_get = client_module.requests.get
    client_module.requests.get = lambda *a, **kw: fake
    try:
        try:
            get_weather("NoSuchCity", api_key="dummy-key")
        except WeatherError as exc:
            print("✅ Ошибка 'город не найден':", exc)
        else:
            raise AssertionError("Ожидалась WeatherError, но её не было")
    finally:
        client_module.requests.get = original_get


if __name__ == "__main__":
    test_success_with_mock()
    test_missing_api_key()
    test_city_not_found()
    print("\nВсе проверки пройдены.")
