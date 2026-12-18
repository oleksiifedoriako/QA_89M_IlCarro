"""Page Object страницы входа IlCarro (HW 02.12.2026).

Страница знает, ГДЕ элементы (локаторы) и ЧТО с ними можно делать (методы).
Проверок (assert) здесь нет: они находятся в тесте.
Локаторы перенесены из locators/login_locators.py (HW 30.11.2026). Импортировать
тот файл нельзя: его код на уровне модуля сразу запускает браузер.
"""
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    # Основной адрес сайта. На запасную копию тест сам не переключается,
    # чтобы не отправлять логин и пароль на другой адрес незаметно.
    URL = "https://ilcarro.web.app/"

    # --- Локаторы: кортежи (стратегия, значение) ---
    # Ссылка "Log in" в шапке; хвост href меняется, поэтому ^= ("начинается с")
    LOGIN_LINK = (By.CSS_SELECTOR, "a.navigation-link[href^='/login']")
    # Заголовок страницы входа
    LOGIN_TITLE = (By.CSS_SELECTOR, "h1.title")
    EMAIL_INPUT = (By.ID, "email")
    PASSWORD_INPUT = (By.ID, "password")
    # Кнопка "Y'alla!"; при пустой форме она disabled
    YALLA_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    # Диалог после входа: сообщение "Logged in success" и кнопка "Ok"
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "div.dialog-container h2.message")
    OK_BUTTON = (By.XPATH, "//button[normalize-space()='Ok']")
    # Аналог кнопки "Sign out" из задания: на IlCarro это ссылка "Logout" в шапке
    LOGOUT_LINK = (By.XPATH, "//a[normalize-space()='Logout']")

    def open(self):
        """Открыть сайт и перейти на страницу входа по ссылке "Log in"."""
        logger.info("Открываем страницу входа")
        self.driver.get(self.URL)
        self.click(self.LOGIN_LINK)
        # Angular меняет страницу без перезагрузки - ждём URL и заголовок
        self.wait.until(EC.url_contains("/login"), message="Не открылся URL /login")
        self.wait.until(
            EC.text_to_be_present_in_element(self.LOGIN_TITLE, "Log in"),
            message="Нет заголовка 'Log in'",
        )

    # secret=True: email и пароль не попадают в лог-файл
    def enter_email(self, email):
        self.type_text(self.EMAIL_INPUT, email, secret=True)

    def enter_password(self, password):
        self.type_text(self.PASSWORD_INPUT, password, secret=True)

    def submit(self):
        # click() ждёт, пока кнопка перестанет быть disabled
        self.click(self.YALLA_BUTTON)

    def login(self, email, password):
        """Весь сценарий входа: заполнить форму и отправить её."""
        logger.info("Вход в аккаунт")
        self.enter_email(email)
        self.enter_password(password)
        self.submit()

    def get_success_message(self):
        return self.get_text(self.SUCCESS_MESSAGE)

    def close_dialog(self):
        self.click(self.OK_BUTTON)

    def is_logout_displayed(self):
        return self.is_displayed(self.LOGOUT_LINK)
