"""Selenium Event Listener (HW 17.12.2026).

EventFiringWebDriver - "обёртка" над обычным драйвером. Каждый вызов
(driver.get, find_element, click, send_keys...) он передаёт настоящему драйверу,
а до и после вызова дёргает методы слушателя (listener): before_*/after_*.
Так логирование действий находится в одном месте, а не в каждом методе страниц.

Методы, которые здесь не переопределены, остаются пустыми (из AbstractEventListener).
Подключение: EventFiringWebDriver(webdriver.Chrome(), SeleniumEventListener())
(см. фикстуру driver в conftest.py).
"""
import logging

from selenium.webdriver.support.abstract_event_listener import AbstractEventListener

logger = logging.getLogger(__name__)


def _describe(element):
    """Короткое описание элемента для лога: тег, id и первые символы текста.

    Значения полей (value) не читаем: в поле пароля оно секретное.
    """
    try:
        tag = element.tag_name
        element_id = element.get_attribute("id")
        text = (element.text or "").strip().replace("\n", " ")[:40]
    except Exception:  # элемент мог исчезнуть со страницы (stale) - лог не должен падать
        return "<element>"
    description = f"<{tag}"
    if element_id:
        description += f" id='{element_id}'"
    description += ">"
    if text:
        description += f" '{text}'"
    return description


class SeleniumEventListener(AbstractEventListener):

    # --- Переходы по страницам ---
    def before_navigate_to(self, url, driver):
        logger.info("Открываем URL: %s", url)

    def after_navigate_to(self, url, driver):
        logger.debug("Открыт URL: %s | title='%s'", driver.current_url, driver.title)

    # --- Поиск элементов ---
    # Вызывается на КАЖДЫЙ find_element, в том числе на каждую попытку внутри
    # WebDriverWait, поэтому уровень DEBUG (только в файл)
    def before_find(self, by, value, driver):
        logger.debug("Поиск: by=%s, value=%s", by, value)

    # --- Клики ---
    def before_click(self, element, driver):
        logger.debug("Клик: %s", _describe(element))

    def after_click(self, element, driver):
        logger.debug("Клик выполнен")

    # --- Ввод текста (send_keys) и clear() ---
    # Сам текст в слушатель не передаётся - и это хорошо: пароль не попадёт в лог
    def before_change_value_of(self, element, driver):
        logger.debug("Изменение значения поля: %s", _describe(element))

    # --- JavaScript ---
    def before_execute_script(self, script, driver):
        logger.debug("execute_script: %s", script[:80])

    # --- Закрытие браузера ---
    def before_quit(self, driver):
        logger.debug("Закрываем браузер")

    # --- Исключения WebDriver ---
    # NoSuchElementException внутри WebDriverWait - это нормальная часть ожидания
    # (элемента ещё нет, wait пробует снова), поэтому такие ошибки пишем как DEBUG.
    # Остальные исключения - ERROR: это реальная проблема.
    def on_exception(self, exception, driver):
        name = type(exception).__name__
        if name in ("NoSuchElementException", "StaleElementReferenceException"):
            logger.debug("WebDriver: %s (ожидание продолжается)", name)
        else:
            message = (getattr(exception, "msg", None) or str(exception)).splitlines()
            logger.error("WebDriver exception: %s: %s", name, message[0] if message else "")
