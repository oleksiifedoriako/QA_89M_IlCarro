"""Базовый класс всех страниц (Page Object Model).

Здесь общие действия с элементами: дождаться, кликнуть, ввести текст,
прочитать текст. Конкретные страницы (LoginPage и др.) наследуются от BasePage
и не повторяют код ожиданий.
"""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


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
        # element_to_be_clickable = элемент виден И включён (не disabled)
        self.wait.until(
            EC.element_to_be_clickable(locator),
            message=f"Элемент не стал кликабельным: {locator}",
        ).click()

    def type_text(self, locator, text):
        element = self.find_visible(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        return self.find_visible(locator).text

    def is_displayed(self, locator):
        """True, если элемент появился за таймаут, иначе False (без исключения).

        Так assert с понятным сообщением остаётся в тесте, а не в странице.
        """
        try:
            return self.find_visible(locator).is_displayed()
        except TimeoutException:
            return False
