# weather-one-liner

Минимальный клиент для OpenWeather API, который возвращает погоду одной строкой.

## Установка

```bash
pip install my_weather_client_goldenflex
```

## Использование

```python
from my_weather_client_goldenflex import get_weather

# Ключ можно передать явно
print(get_weather("Moscow", api_key="ваш_ключ"))
# => "Moscow: +5°C, облачно"

# Или через переменную окружения OPENWEATHER_API_KEY
```

## Лицензия

MIT
