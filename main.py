import os
import certifi
os.environ['SSL_CERT_FILE'] = certifi.where()
os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()

from logger import logger
from database import init_db
from telegram_bot import bot
import config

if __name__ == '__main__':
    logger.info("Бот запускается...")
    if not config.BOT_TOKEN or ':' not in config.BOT_TOKEN:
        logger.error("Токен не установлен или некорректен!")
        exit(1)

    init_db()
    logger.info("Бот запущен и готов к работе")
    try:
        bot.polling(non_stop=True)  # заменили infinity_polling
    except Exception as e:
        logger.exception("Критическая ошибка в polling")