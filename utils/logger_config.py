"""Настройка логирования (logging) для всего набора тестов (HW 17.12.2026).

Один корневой логгер (root) и два обработчика (handler):
  - консоль - уровень INFO: только основные шаги, чтобы вывод не "тонул" в деталях;
  - файл logs/test_<дата-время>.log - уровень DEBUG: всё, включая каждый поиск
    и клик WebDriver из SeleniumEventListener. По файлу можно восстановить,
    что происходило перед падением теста.

Уровни по возрастанию важности: DEBUG < INFO < WARNING < ERROR < CRITICAL.
Сообщение проходит, если его уровень >= уровня логгера И >= уровня обработчика.

Модули получают свой логгер так: logger = logging.getLogger(__name__).
Имя (__name__ = "pages.add_car_page" и т.п.) попадает в строку лога (%(name)s),
а сами сообщения "всплывают" до корневого логгера и его обработчиков.
"""
import logging
from datetime import datetime
from pathlib import Path

# Корень проекта: utils/logger_config.py -> parents[1] = папка QA_89M_IlCarro
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = PROJECT_ROOT / "logs"

# Формат строки: время | уровень | имя логгера | сообщение
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configure_logger():
    """Настроить корневой логгер и вернуть путь к файлу лога.

    Вызывается один раз за запуск pytest (фикстура scope="session" в conftest.py).
    """
    LOGS_DIR.mkdir(exist_ok=True)
    # Новый файл на каждый запуск: старые логи не перезаписываются
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_path = LOGS_DIR / f"test_{timestamp}.log"

    root = logging.getLogger()
    # Сам логгер пропускает всё, фильтруют уже обработчики
    root.setLevel(logging.DEBUG)

    # Внутренние логгеры Selenium и urllib3 на DEBUG пишут каждый HTTP-запрос
    # к chromedriver - это сотни строк на тест. Оставляем только предупреждения.
    logging.getLogger("selenium").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    formatter = logging.Formatter(LOG_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # encoding="utf-8" - иначе русский текст в файле на Windows ломается (cp1251/cp1252)
    file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Удаляем НАШИ обработчики от прошлого вызова, чтобы строки не дублировались.
    # Обработчики самого pytest (LogCaptureHandler) не трогаем: через них
    # pytest показывает логи упавшего теста в разделе "Captured log".
    for handler in list(root.handlers):
        if getattr(handler, "_ilcarro", False):
            root.removeHandler(handler)
            handler.close()
    for handler in (console_handler, file_handler):
        handler._ilcarro = True  # метка "это наш обработчик"
        root.addHandler(handler)

    return log_path
