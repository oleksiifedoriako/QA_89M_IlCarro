"""Базовый класс всех страниц (Page Object Model).

Здесь общие действия с элементами: дождаться, кликнуть, ввести текст,
прочитать текст. Конкретные страницы (LoginPage и др.) наследуются от BasePage
и не повторяют код ожиданий.

HW 17.12.2026: добавлено логирование шагов (logging) и методы для <select>
и состояния кнопок. Низкоуровневые действия (каждый find/click) пишет
SeleniumEventListener, а здесь - понятные человеку шаги.
"""
import logging

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

# У каждого модуля свой логгер; имя "pages.base_page" видно в строке лога
logger = logging.getLogger(__name__)


class BasePage:
    # Таймаут явных ожиданий в секундах
    TIMEOUT = 15

    def __init__(self, driver):
        # driver создаёт фикстура в conftest.py, страница его только использует
        self.driver = driver
        self.wait = WebDriverWait(driver, self.TIMEOUT)

    def find_visible(self, locator):
        return self.wait.until(
            EC.visibility_of_element_located(locator),
            message=f"Элемент не появился на странице: {locator}",
        )

    def click(self, locator):
        logger.debug("Клик по %s", locator)
        # element_to_be_clickable = элемент виден И включён (не disabled)
        self.wait.until(
            EC.element_to_be_clickable(locator),
            message=f"Элемент не стал кликабельным: {locator}",
        ).click()

    def type_text(self, locator, text, secret=False):
        """Очистить поле и ввести текст.

        secret=True - значение не пишется в лог (пароль, email):
        лог-файлы читают другие люди, секреты туда попадать не должны.
        """
        shown = "***" if secret else repr(text)
        logger.debug("Ввод %s в %s", shown, locator)
        element = self.find_visible(locator)
        element.clear()
        element.send_keys(text)

    def select_by_value(self, locator, value):
        """Выбрать пункт в выпадающем списке <select> по атрибуту value."""
        logger.debug("Выбор value=%r в %s", value, locator)
        Select(self.find_visible(locator)).select_by_value(value)

    def get_text(self, locator):
        return self.find_visible(locator).text

    def is_enabled(self, locator):
        """Включён ли элемент (у кнопки нет атрибута disabled)."""
        return self.find_visible(locator).is_enabled()

    def is_displayed(self, locator):
        """True, если элемент появился за таймаут, иначе False (без исключения).

        Так assert с понятным сообщением остаётся в тесте, а не в странице.
        """
        try:
            return self.find_visible(locator).is_displayed()
        except TimeoutException:
            logger.debug("Элемент не появился за %s c: %s", self.TIMEOUT, locator)
            return False
