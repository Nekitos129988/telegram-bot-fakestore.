import requests
from typing import List, Dict, Optional
from logger import logger
import config


class FakeStoreAPI:
    """Клиент для работы с Fake Store API"""

    BASE_URL = config.API_BASE_URL

    @classmethod
    def get_categories(cls) -> List[str]:
        """Получить список категорий товаров"""
        try:
            resp = requests.get(f"{cls.BASE_URL}/products/categories")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Ошибка получения категорий: {e}")
            return []

    @classmethod
    def get_products_by_category(cls, category: str) -> List[Dict]:
        """Получить товары по категории"""
        try:
            resp = requests.get(f"{cls.BASE_URL}/products/category/{category}")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Ошибка получения товаров категории {category}: {e}")
            return []

    @classmethod
    def filter_products_by_price(cls, products: List[Dict], min_price: float, max_price: float) -> List[Dict]:
        """Отфильтровать товары по диапазону цен"""
        return [p for p in products if min_price <= p['price'] <= max_price]

    @classmethod
    def sort_products_by_price(cls, products: List[Dict], reverse: bool = False) -> List[Dict]:
        """Отсортировать товары по цене (по возрастанию или убыванию)"""
        return sorted(products, key=lambda p: p['price'], reverse=reverse)