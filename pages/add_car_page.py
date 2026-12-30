"""Page Object формы добавления автомобиля "Let the car work" (HW 17.12.2026).

Адрес: https://ilcarro.web.app/let-car-work
Форма (Angular Reactive Forms): Location (Google Places), Manufacture, Model, Year,
Fuel (<select>), Seats, Car class, Car registration number, Price, About, Photos.
Кнопка Submit выключена (disabled), пока форма невалидна.
После успешной отправки появляется диалог: заголовок "Car added",
сообщение "<Manufacture> <Model> added successful" и кнопки
"Show car" / "Add another car" / "Search cars".

Поле Location принимает значение ТОЛЬКО после выбора подсказки Google Places:
просто введённый текст форма считает ошибкой ("Wrong address").
Фото необязательны (в коде сайта проверка фото закомментирована), поэтому
тест их не загружает.
"""
import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class GooglePlacesUnavailableError(Exception):
    """Google вместо подсказок показал окно "This page can't load Google Maps correctly".

    Отдельный класс нужен для xfail(raises=...): известная поломка сайта отличается
    от любого другого таймаута (сломался локатор, не прошёл вход, нет диалога).
    """


class AddCarPage(BasePage):
    URL = "https://ilcarro.web.app/let-car-work"

    # --- Локаторы ---
    # Ссылка "Let the car work" в шапке (есть и в подвале - берём из навигации)
    LET_CAR_WORK_LINK = (By.CSS_SELECTOR, "a.navigation-link[href='/let-car-work']")
    # У всех полей есть уникальный id - самый надёжный локатор
    LOCATION_INPUT = (By.ID, "pickUpPlace")
    # Выпадающий список подсказок Google Places (создаёт скрипт Google в конце <body>)
    PLACE_SUGGESTION = (By.CSS_SELECTOR, ".pac-container .pac-item")
    # Окно ошибки Google в том же контейнере: "This page can't load Google Maps correctly" + OK
    PLACES_ERROR = (By.CSS_SELECTOR, ".pac-container .dismissButton")
    # Выбранный город показывается под полем Location
    ADDRESS_DATA = (By.CSS_SELECTOR, "div.address-data")
    MAKE_INPUT = (By.ID, "make")
    MODEL_INPUT = (By.ID, "model")
    YEAR_INPUT = (By.ID, "year")
    FUEL_SELECT = (By.ID, "fuel")
    SEATS_INPUT = (By.ID, "seats")
    # id="class", а formcontrolname="carClass" - в локаторе важен именно id
    CAR_CLASS_INPUT = (By.ID, "class")
    SERIAL_NUMBER_INPUT = (By.ID, "serialNumber")
    PRICE_INPUT = (By.ID, "price")
    ABOUT_TEXTAREA = (By.ID, "about")
    # На странице одна форма и одна кнопка type="submit" (текст "Submit")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "form button[type='submit']")
    # Диалог результата (тот же компонент, что и после входа)
    DIALOG_TITLE = (By.CSS_SELECTOR, "div.dialog-container h1.title")
    DIALOG_MESSAGE = (By.CSS_SELECTOR, "div.dialog-container h2.message")

    @staticmethod
    def field_error(field_id):
        """Локатор текста ошибки под конкретным полем.

        Разметка: <div class="input-container"> <input id="year"> <div class="error">..</div>
        Ошибка - "сосед" (following-sibling) поля внутри того же контейнера.
        Angular показывает её, только когда поле touched (с него ушёл фокус).
        """
        return (By.XPATH, f"//*[@id='{field_id}']/following-sibling::div[contains(@class,'error')]")

    # --- Действия ---
    def open(self):
        """Открыть форму по ссылке "Let the car work" с главной страницы."""
        logger.info("Открываем форму 'Let the car work'")
        self.driver.get("https://ilcarro.web.app/")
        self.click(self.LET_CAR_WORK_LINK)
        self.wait.until(EC.url_contains("/let-car-work"), message="Не открылся URL /let-car-work")
        self.find_visible(self.MAKE_INPUT)

    def select_location(self, city):
        """Ввести город и выбрать первую подсказку Google Places.

        Если Google показал окно ошибки - GooglePlacesUnavailableError. Если не
        появилось ни подсказок, ни окна - обычный TimeoutException.
        """
        logger.info("Выбор локации: %s", city)
        self.type_text(self.LOCATION_INPUT, city)
        # Ответ Google приходит асинхронно: ждём ЛИБО подсказку, ЛИБО окно ошибки
        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(self.PLACE_SUGGESTION),
                EC.visibility_of_element_located(self.PLACES_ERROR),
            ),
            message="Google Places не показал ни подсказок, ни окна ошибки",
        )
        if self.driver.find_elements(*self.PLACES_ERROR):
            raise GooglePlacesUnavailableError("This page can't load Google Maps correctly")
        self.click(self.PLACE_SUGGESTION)
        self.wait.until(
            lambda d: d.find_element(*self.ADDRESS_DATA).text.strip() != "",
            message="Город не выбран: под полем Location пусто",
        )

    def type_and_leave(self, locator, text):
        """Ввести значение и уйти с поля (TAB), чтобы Angular отметил его touched."""
        self.type_text(locator, text)
        self.find_visible(locator).send_keys(Keys.TAB)

    def fill_car_details(self, car):
        """Заполнить всё, кроме Location (её выбирает select_location)."""
        logger.info("Заполняем форму машины: %s %s, номер %s",
                    car.manufacture, car.model, car.serial_number)
        self.type_text(self.MAKE_INPUT, car.manufacture)
        self.type_text(self.MODEL_INPUT, car.model)
        self.type_text(self.YEAR_INPUT, car.year)
        self.select_by_value(self.FUEL_SELECT, car.fuel)
        self.type_text(self.SEATS_INPUT, car.seats)
        self.type_text(self.CAR_CLASS_INPUT, car.car_class)
        self.type_text(self.SERIAL_NUMBER_INPUT, car.serial_number)
        self.type_text(self.PRICE_INPUT, car.price)
        if car.about:
            self.type_text(self.ABOUT_TEXTAREA, car.about)

    def submit(self):
        logger.info("Отправляем форму")
        self.click(self.SUBMIT_BUTTON)

    def add_car(self, car):
        """Полный сценарий добавления машины."""
        self.select_location(car.location)
        self.fill_car_details(car)
        self.submit()

    def is_submit_enabled(self):
        return self.is_enabled(self.SUBMIT_BUTTON)

    def is_field_valid(self, field_id):
        """Считает ли форма поле корректным.

        Angular сам ставит полю класс ng-valid или ng-invalid. Submit для этого не
        подходит: без Location он выключен всегда, даже если само поле заполнено верно.
        """
        classes = self.find_visible((By.ID, field_id)).get_attribute("class").split()
        return "ng-valid" in classes

    def get_field_value(self, field_id):
        """Что реально оказалось в поле после ввода."""
        return self.find_visible((By.ID, field_id)).get_attribute("value")

    def has_field_error(self, field_id):
        """Есть ли сейчас текст ошибки под полем (без ожидания)."""
        return len(self.driver.find_elements(*self.field_error(field_id))) > 0

    def get_field_error(self, field_id):
        return self.get_text(self.field_error(field_id)).strip()

    def get_dialog_title(self):
        return self.get_text(self.DIALOG_TITLE).strip()

    def get_dialog_message(self):
        return self.get_text(self.DIALOG_MESSAGE).strip()
