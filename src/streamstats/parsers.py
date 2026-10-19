import csv
import json
import logging
from pathlib import Path

from . import errors
from .models import validate_and_create_event

logger = logging.getLogger("streamstats")



def read_jsonl_file(path: str, skip_invalid: bool, analyzer):
    """построчная читка jsonl + валидация файла"""

    file_path = Path(path)
    with file_path.open(encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            line_str = line.strip()

            if not line_str:
                continue

            try:
                #парсим в словарь
                raw_data = json.loads(line_str)

                #валидация + создание события
                event = validate_and_create_event(raw_data)
                yield event


            except (
                json.JSONDecodeError,
                errors.InvalidEventError,
                errors.InvalidTimestampError) as e:

                if skip_invalid:
                    analyzer.skipped_count += 1

                    logger.warning(
                        f"Пропущена строка {line_no} в файле {file_path.name}: {e}"
                    )

                    continue

                else:
                    raise e


def read_csv_file(path: Path, skip_invalid: bool, analyzer):
    """построчная читка csv + валидация файла"""

    file_path = Path(path)
    with file_path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            line_no = reader.line_num
            try:
                event = validate_and_create_event(row)
                yield event

            except (errors.InvalidEventError, errors.InvalidTimestampError) as e:

                if skip_invalid:
                    analyzer.skipped_count += 1

                    logger.warning(
                        f"Пропущена строка {line_no} в файле {file_path.name}: {e}"
                    )

                    yield None

                else:
                    raise e

