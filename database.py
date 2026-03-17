from peewee import *
from datetime import datetime
from logger import logger

db = SqliteDatabase('history.db')

class BaseModel(Model):
    class Meta:
        database = db

class History(BaseModel):
    user_id = IntegerField()
    command = CharField()
    parameters = TextField()  # сохраняем параметры запроса в JSON-подобном виде
    timestamp = DateTimeField(default=datetime.now)

def init_db():
    """Создание таблиц при первом запуске"""
    with db:
        db.create_tables([History])
    logger.info("База данных инициализирована")

def add_history(user_id: int, command: str, parameters: dict):
    """Добавить запись в историю"""
    try:
        History.create(
            user_id=user_id,
            command=command,
            parameters=str(parameters)
        )
        logger.debug(f"Запись истории добавлена: user={user_id}, command={command}")
    except Exception as e:
        logger.error(f"Ошибка добавления истории: {e}")

def get_user_history(user_id: int, limit: int = 10):
    """Получить последние limit записей пользователя"""
    try:
        query = (History
                 .select()
                 .where(History.user_id == user_id)
                 .order_by(History.timestamp.desc())
                 .limit(limit))
        return list(query)
    except Exception as e:
        logger.error(f"Ошибка получения истории: {e}")
        return []