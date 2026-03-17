import telebot
print("OK")
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from logger import logger
import config
from api_client import FakeStoreAPI
from database import add_history, get_user_history

bot = telebot.TeleBot(config.BOT_TOKEN)


# Создаём клавиатуру с основными командами
def main_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        KeyboardButton("/low"),
        KeyboardButton("/high"),
        KeyboardButton("/custom"),
        KeyboardButton("/history"),
        KeyboardButton("/help")
    )
    return markup


# Обработчик команды /start
@bot.message_handler(commands=['start'])
def start_message(message):
    logger.info(f"Пользователь {message.from_user.id} запустил бота")
    bot.send_message(
        message.chat.id,
        "Привет! Я бот для поиска товаров из Fake Store API.\n"
        "Используй кнопки или команды:\n"
        "/low - самые дешёвые товары\n"
        "/high - самые дорогие товары\n"
        "/custom - товары в диапазоне цен\n"
        "/history - история запросов\n"
        "/help - помощь",
        reply_markup=main_keyboard()
    )


# Обработчик команды /help
@bot.message_handler(commands=['help'])
def help_message(message):
    help_text = (
        "Команды бота:\n"
        "/low - показать самые дешёвые товары в выбранной категории\n"
        "/high - показать самые дорогие товары в выбранной категории\n"
        "/custom - показать товары из категории в заданном диапазоне цен\n"
        "/history - показать последние 10 запросов\n\n"
        "После ввода команды следуйте инструкциям бота.\n"
        "Максимальное количество товаров в выдаче: {}"
    ).format(config.MAX_ITEMS)
    bot.send_message(message.chat.id, help_text)


# Обработчик команды /low
@bot.message_handler(commands=['low'])
def low_command(message):
    logger.info(f"Пользователь {message.from_user.id} вызвал /low")
    msg = bot.send_message(
        message.chat.id,
        "Введите категорию товаров (например, electronics, jewelery, men's clothing, women's clothing):"
    )
    bot.register_next_step_handler(msg, process_low_category)


def process_low_category(message):
    category = message.text.strip()
    user_id = message.from_user.id
    products = FakeStoreAPI.get_products_by_category(category)
    if not products:
        bot.send_message(message.chat.id, "Категория не найдена или товары отсутствуют.")
        return
    # Сортируем по возрастанию цены
    sorted_products = FakeStoreAPI.sort_products_by_price(products, reverse=False)
    # Запрашиваем количество
    msg = bot.send_message(
        message.chat.id,
        f"Сколько товаров показать? (не больше {config.MAX_ITEMS})"
    )
    bot.register_next_step_handler(msg, process_low_count, sorted_products, category)


def process_low_count(message, products, category):
    try:
        count = int(message.text.strip())
        if count <= 0:
            raise ValueError
        if count > config.MAX_ITEMS:
            count = config.MAX_ITEMS
    except:
        bot.send_message(message.chat.id, "Пожалуйста, введите целое положительное число.")
        return

    result = products[:count]
    # Сохраняем в историю
    add_history(message.from_user.id, "/low", {"category": category, "count": count})
    # Отправляем результат
    send_products(message.chat.id, result)


# Обработчик команды /high (аналогично, но сортировка по убыванию)
@bot.message_handler(commands=['high'])
def high_command(message):
    logger.info(f"Пользователь {message.from_user.id} вызвал /high")
    msg = bot.send_message(
        message.chat.id,
        "Введите категорию товаров (например, electronics, jewelery, men's clothing, women's clothing):"
    )
    bot.register_next_step_handler(msg, process_high_category)


def process_high_category(message):
    category = message.text.strip()
    products = FakeStoreAPI.get_products_by_category(category)
    if not products:
        bot.send_message(message.chat.id, "Категория не найдена или товары отсутствуют.")
        return
    sorted_products = FakeStoreAPI.sort_products_by_price(products, reverse=True)
    msg = bot.send_message(
        message.chat.id,
        f"Сколько товаров показать? (не больше {config.MAX_ITEMS})"
    )
    bot.register_next_step_handler(msg, process_high_count, sorted_products, category)


def process_high_count(message, products, category):
    try:
        count = int(message.text.strip())
        if count <= 0:
            raise ValueError
        if count > config.MAX_ITEMS:
            count = config.MAX_ITEMS
    except:
        bot.send_message(message.chat.id, "Пожалуйста, введите целое положительное число.")
        return

    result = products[:count]
    add_history(message.from_user.id, "/high", {"category": category, "count": count})
    send_products(message.chat.id, result)


# Обработчик команды /custom
@bot.message_handler(commands=['custom'])
def custom_command(message):
    logger.info(f"Пользователь {message.from_user.id} вызвал /custom")
    msg = bot.send_message(
        message.chat.id,
        "Введите категорию товаров:"
    )
    bot.register_next_step_handler(msg, process_custom_category)


def process_custom_category(message):
    category = message.text.strip()
    # Сохраняем категорию во временном контексте (можно использовать FSM, но для простоты передаём через next_step)
    msg = bot.send_message(
        message.chat.id,
        "Введите минимальную цену (число):"
    )
    bot.register_next_step_handler(msg, process_custom_min, category)


def process_custom_min(message, category):
    try:
        min_price = float(message.text.strip())
    except:
        bot.send_message(message.chat.id, "Некорректное число. Попробуйте снова.")
        return
    msg = bot.send_message(
        message.chat.id,
        "Введите максимальную цену (число):"
    )
    bot.register_next_step_handler(msg, process_custom_max, category, min_price)


def process_custom_max(message, category, min_price):
    try:
        max_price = float(message.text.strip())
    except:
        bot.send_message(message.chat.id, "Некорректное число. Попробуйте снова.")
        return

    if min_price > max_price:
        bot.send_message(message.chat.id, "Минимальная цена не может быть больше максимальной.")
        return

    products = FakeStoreAPI.get_products_by_category(category)
    if not products:
        bot.send_message(message.chat.id, "Категория не найдена или товары отсутствуют.")
        return

    filtered = FakeStoreAPI.filter_products_by_price(products, min_price, max_price)
    if not filtered:
        bot.send_message(message.chat.id, "Нет товаров в указанном диапазоне цен.")
        return

    msg = bot.send_message(
        message.chat.id,
        f"Сколько товаров показать? (не больше {config.MAX_ITEMS})"
    )
    bot.register_next_step_handler(msg, process_custom_count, filtered, category, min_price, max_price)


def process_custom_count(message, products, category, min_price, max_price):
    try:
        count = int(message.text.strip())
        if count <= 0:
            raise ValueError
        if count > config.MAX_ITEMS:
            count = config.MAX_ITEMS
    except:
        bot.send_message(message.chat.id, "Пожалуйста, введите целое положительное число.")
        return

    result = products[:count]
    add_history(message.from_user.id, "/custom",
                {"category": category, "min": min_price, "max": max_price, "count": count})
    send_products(message.chat.id, result)


# Обработчик команды /history
@bot.message_handler(commands=['history'])
def history_command(message):
    user_id = message.from_user.id
    records = get_user_history(user_id, limit=10)
    if not records:
        bot.send_message(message.chat.id, "История запросов пуста.")
        return

    text = "Последние 10 запросов:\n\n"
    for rec in records:
        text += f"{rec.timestamp.strftime('%d.%m.%Y %H:%M')} – {rec.command} {rec.parameters}\n"
    bot.send_message(message.chat.id, text)


# Функция отправки товаров (с фото, названием, ценой)
def send_products(chat_id, products):
    for prod in products:
        title = prod['title']
        price = prod['price']
        image = prod['image']
        caption = f"<b>{title}</b>\n💰 Цена: ${price}"
        try:
            bot.send_photo(chat_id, image, caption=caption, parse_mode='HTML')
        except Exception as e:
            logger.error(f"Ошибка отправки фото: {e}")
            # Если фото не отправилось, отправляем текст
            bot.send_message(chat_id, f"{title}\nЦена: ${price}")


# Обработчик некорректных сообщений
@bot.message_handler(func=lambda message: True)
def handle_all(message):
    bot.send_message(
        message.chat.id,
        "Я понимаю только команды: /low, /high, /custom, /history, /help",
        reply_markup=main_keyboard()
    )