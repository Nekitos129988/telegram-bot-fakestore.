import os

# Токен бота получаем из переменной окружения или указываем напрямую
BOT_TOKEN = os.getenv("BOT_TOKEN", "ВАШ_ТОКЕН_СЮДА")
# Максимальное количество товаров в выдаче
MAX_ITEMS = 10
# URL API
API_BASE_URL = "https://fakestoreapi.com"