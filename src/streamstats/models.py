from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict

from streamstats.errors import InvalidEventError, InvalidTimestampError

LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
REQUIRED_FIELDS = {"timestamp", "level", "source", "message"}


@dataclass(frozen=True)
class Event:
    timestamp: datetime
    level: str
    source: str
    message: str


def validate_and_create_event(raw_data: Dict[str, Any]) -> Event:



    #проверка что был передан словарь
    if not isinstance(raw_data, dict):
        raise InvalidEventError("Событие должно быть словарем")

    #наличие обязательных полей
    for field in REQUIRED_FIELDS:

        if field not in raw_data:
            raise InvalidEventError(f"Отсутствует обязательное поле: '{field}'")


    #извлечение полей
    level = raw_data["level"].strip()
    source = raw_data["source"].strip()
    message = raw_data["message"]


    #проверка что уровень в списке
    if level not in LEVELS:
        raise InvalidEventError(f"Недопустимый уровень логирования: '{level}'")

    #проверка что source не пустая строка
    if not source:
        raise InvalidEventError("Поле 'source' не может быть пустой строкой")

    #проверка что сообщение это строка
    if not isinstance(message, str):
        raise InvalidEventError("Поле 'message' должна быть строкой")

    try:
        #проверка что timestamp совпадает с iso 8601
        timestamp = datetime.fromisoformat(raw_data["timestamp"])

    except (ValueError, TypeError) as e:
        raise InvalidTimestampError(
            f"Неверный формат времени '{raw_data.get('timestamp')}': {e}"
        )



    return Event(
        timestamp=timestamp,
        level=level,
        source=source,
        message=message
    )
