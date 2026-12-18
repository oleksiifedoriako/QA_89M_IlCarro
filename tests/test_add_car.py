"""HW 17.12.2026 - добавление автомобиля на IlCarro (форма "Let the car work").

1) TestAddCarFormValidation - проверки формы БЕЗ входа и БЕЗ отправки:
   Submit выключен для пустой/неполной формы, под полями появляются ошибки.
   Один браузер на класс (class_driver), перед каждым тестом страница открывается заново.
2) test_add_car_positive - добавление машины залогиненным пользователем.
   Нужны ILCARRO_EMAIL / ILCARRO_PASSWORD, иначе тест пропускается (skip).

Запуск (из корня проекта):
    python -m pytest tests/test_add_car.py -v
"""
import logging

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from models.car import valid_car
from pages.add_car_page import AddCarPage

logger = logging.getLogger(__name__)


class TestAddCarFormValidation:
    """Валидация формы. На сайте ничего не создаётся - форма не отправляется."""

    @pytest.fixture(autouse=True)
    def page(self, class_driver):
        """function-фикстура внутри класса: перед КАЖДЫМ тестом чистая форма.

        Сайт сохраняет недозаполненную форму в localStorage/sessionStorage
        и восстанавливает её при следующем открытии. Браузер у класса общий,
        поэтому хранилища очищаем - иначе тест увидит данные предыдущего.
        """
        page = AddCarPage(class_driver)
        page.open()
        class_driver.execute_script("localStorage.clear(); sessionStorage.clear();")
        page.open()
        return page

    def test_submit_disabled_for_empty_form(self, page):
        assert not page.is_submit_enabled(), "Submit должен быть выключен для пустой формы"

    def test_submit_disabled_without_location(self, page):
        # Все поля машины корректны, но город не выбран из подсказок
        page.fill_car_details(valid_car())
        assert not page.is_submit_enabled(), "Без Location форма не должна отправляться"

    # parametrize: один тест - несколько наборов данных; каждый набор в отчёте
    # отдельной строкой (ids), и падение одного не мешает остальным
    @pytest.mark.parametrize(
        "field_id, value, expected_error",
        [
            ("serialNumber", "QA-123456789ABCD", "To long car registration number"),  # 16 символов
            ("year", "3000", "Wrong year"),
            ("seats", "1", "Car must have min 2 seat"),
            ("seats", "21", "To much seats"),
            ("price", "-1", "Price must be positive"),
            ("price", "1001", "To much big price"),
        ],
        ids=["serial_16_chars", "year_future", "seats_1", "seats_21", "price_negative", "price_1001"],
    )
    def test_field_error(self, page, field_id, value, expected_error):
        page.type_and_leave((By.ID, field_id), value)
        assert page.get_field_error(field_id) == expected_error
        assert not page.is_submit_enabled()


# xfail = "ожидаемое падение": на 18.12.2026 подсказки Google Places на сайте не работают
# (в консоли браузера: "You must enable Billing on the Google Cloud Project"),
# город выбрать нельзя, и кнопка Submit остаётся выключенной. Тест честно пытается
# пройти сценарий; если сайт починят, он станет XPASS (strict=False - это не ошибка).
@pytest.mark.xfail(
    reason="Google Places autocomplete on the site is disabled (Google Cloud billing), "
           "Location cannot be selected",
    raises=TimeoutException,
    strict=False,
)
def test_add_car_positive(logged_in_driver):
    page = AddCarPage(logged_in_driver)
    # Уникальный номер в каждом запуске - тест можно повторять
    car = valid_car()
    logger.info("Тестовая машина: %s", car)

    page.open()
    page.add_car(car)

    assert page.get_dialog_title() == "Car added"
    assert page.get_dialog_message() == f"{car.manufacture} {car.model} added successful"
