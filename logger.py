import logging
import sys

# Настройка логирования: вывод в консоль и файл
logging.basicConfig(
    level=logging.INFO,
    format='{asctime} {levelname} {message}',
    style='{',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)