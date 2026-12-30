"""HW 17.12.2026 - добавление автомобиля на IlCarro (форма "Let the car work").

1) TestAddCarFormValidation - проверки формы БЕЗ входа и БЕЗ отправки:
   Submit выключен для пустой/неполной формы, под полями появляются ошибки,
   граничные значения полей (HW 30.12.2026).
   Один браузер на класс (class_driver), перед каждым тестом страница открывается заново.
2) test_select_location - выбор города (xfail: Google Places на сайте сломан).
3) test_add_car_positive - добавление машины залогиненным пользователем.
   Нужны ILCARRO_EMAIL / ILCARRO_PASSWORD, иначе тест пропускается (skip).

Запуск (из корня проекта):
    python -m pytest tests/test_add_car.py -v
"""
import logging
from datetime import date

import pytest
from selenium.webdriver.common.by import By

from models.car import valid_car
from pages.add_car_page import AddCarPage, GooglePlacesUnavailableError

logger = logging.getLogger(__name__)

# Верхняя граница поля Year - текущий год, поэтому вычисляем её, а не пишем числом
CURRENT_YEAR = date.today().year


def known_defect(reason):
    """Метка xfail для подтверждённого дефекта сайта (пояснение - у теста ниже)."""
    return pytest.mark.xfail(reason=f"Дефект сайта: {reason}", raises=AssertionError, strict=True)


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
    # отдельной строкой (ids), и падение одного не мешает остальным.
    # Граничные значения (HW 30.12.2026): ошибки чаще всего живут на краю диапазона,
    # поэтому берём последнее допустимое значение и первое недопустимое
    @pytest.mark.parametrize(
        "field_id, value, expected_error",
        [
            ("year", "-1", "Wrong year"),
            ("year", str(CURRENT_YEAR + 1), "Wrong year"),
            ("seats", "1", "Car must have min 2 seat"),
            ("seats", "21", "To much seats"),
            ("price", "-0.01", "Price must be positive"),
            ("price", "1000.01", "To much big price"),
            ("serialNumber", "A" * 16, "To long car registration number"),
        ],
        ids=["year_negative", "year_next", "seats_1", "seats_21",
             "price_below_0", "price_above_1000", "serial_16_chars"],
    )
    def test_value_outside_boundary(self, page, field_id, value, expected_error):
        page.type_and_leave((By.ID, field_id), value)
        assert page.get_field_error(field_id) == expected_error
        assert not page.is_field_valid(field_id)

    @pytest.mark.parametrize(
        "field_id, value",
        [
            ("year", "0"),
            ("year", str(CURRENT_YEAR)),
            ("seats", "2"),
            ("seats", "3"),
            ("seats", "19"),
            ("seats", "20"),
            ("price", "0"),
            ("price", "0.01"),
            ("price", "999.99"),
            ("price", "1000"),
            ("serialNumber", "A"),
            ("serialNumber", "A" * 14),
            ("serialNumber", "A" * 15),
            ("about", "A" * 500),
        ],
        ids=["year_0", "year_current", "seats_2", "seats_3", "seats_19", "seats_20",
             "price_0", "price_0.01", "price_999.99", "price_1000",
             "serial_1_char", "serial_14_chars", "serial_15_chars", "about_500_chars"],
    )
    def test_value_on_boundary(self, page, field_id, value):
        page.type_and_leave((By.ID, field_id), value)
        # Значение действительно введено, иначе проверка ничего бы не доказала
        assert page.get_field_value(field_id) == value
        assert page.is_field_valid(field_id)
        assert not page.has_field_error(field_id)

    @pytest.mark.parametrize(
        "field_id, expected_error",
        [
            ("make", "Make is required"),
            ("model", "Model is required"),
            ("year", "Year required"),
            ("seats", "Number of seats is required"),
            ("class", "Car class is required"),
            ("serialNumber", "Car registration number is required"),
            ("price", "Price is required"),
        ],
        ids=["make", "model", "year", "seats", "class", "serial", "price"],
    )
    def test_required_field_empty(self, page, field_id, expected_error):
        page.type_and_leave((By.ID, field_id), "")
        assert page.get_field_error(field_id) == expected_error
        assert not page.is_field_valid(field_id)

    # Известные дефекты сайта: форма принимает то, что принимать не должна.
    # raises=AssertionError - ожидаемо падает ТОЛЬКО проверка: таймаут или сломанный
    # локатор останутся настоящим FAILED. strict=True - если сайт исправят, тест
    # станет красным (XPASS) и напомнит убрать метку. reason у каждого дефекта свой.
    @pytest.mark.parametrize(
        "field_id, value",
        [
            pytest.param("about", "A" * 501, id="about_501_chars",
                         marks=known_defect('в поле написано "max 500 chars", но 501 символ принимается')),
            pytest.param("seats", "2.5", id="seats_fraction",
                         marks=known_defect("принимается дробное число мест")),
            pytest.param("year", "2020.5", id="year_fraction",
                         marks=known_defect("принимается дробный год")),
            pytest.param("serialNumber", "   ", id="serial_spaces",
                         marks=known_defect("обязательный номер машины можно заполнить пробелами")),
            pytest.param("make", "   ", id="make_spaces",
                         marks=known_defect("обязательную марку можно заполнить пробелами")),
        ],
    )
    def test_invalid_value_rejected(self, page, field_id, value):
        page.type_and_leave((By.ID, field_id), value)
        # Значение должно реально попасть в поле. pytest.fail - это НЕ AssertionError,
        # поэтому сбой ввода даст FAILED, а не XFAIL. Так же заметим и исправление
        # сайта через maxlength, когда поле просто обрежет лишний текст
        if page.get_field_value(field_id) != value:
            pytest.fail("Поле не содержит введённое значение")
        # Единственный assert: именно его падение и есть известный дефект
        assert not page.is_field_valid(field_id), "Форма приняла недопустимое значение"


# Подсказки Google Places на сайте не работают (в консоли браузера: "You must enable
# Billing on the Google Cloud Project"), поэтому город выбрать нельзя.
# raises=GooglePlacesUnavailableError: ожидаемой считается только эта поломка. Раньше здесь
# был TimeoutException, и xfail скрыл бы любой другой таймаут, даже неудачный вход.
google_places_broken = pytest.mark.xfail(
    reason="Google Places on the site is disabled (Google Cloud billing), Location cannot be selected",
    raises=GooglePlacesUnavailableError,
    strict=True,
)


@google_places_broken
def test_select_location(driver):
    """Выбор города не требует входа - известная поломка проверяется в каждом прогоне."""
    page = AddCarPage(driver)
    page.open()
    page.select_location("Tel Aviv")


@google_places_broken
def test_add_car_positive(logged_in_driver):
    page = AddCarPage(logged_in_driver)
    # Уникальный номер в каждом запуске - тест можно повторять
    car = valid_car()
    logger.info("Тестовая машина: %s", car)

    page.open()
    page.add_car(car)

    assert page.get_dialog_title() == "Car added"
    assert page.get_dialog_message() == f"{car.manufacture} {car.model} added successful"
