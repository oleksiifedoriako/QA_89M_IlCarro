"""Общие фикстуры и хуки pytest (HW 17.12.2026, по аналогии с PhoneBook).

Область действия фикстуры (scope) - сколько живёт её результат:
  - session  - один раз на весь запуск pytest (настройка логов, опции Chrome, учётные данные);
  - module   - один раз на файл с тестами (проверка, что сайт вообще отвечает);
  - class    - один раз на класс тестов (общий браузер для быстрых проверок формы без входа);
  - function - заново для каждого теста (браузер и вход в аккаунт: тесты не зависят друг от друга).
Правило выбора: чем "дороже" создать объект и чем меньше у него состояния, тем шире scope.
Браузер с залогиненным пользователем хранит состояние (cookies, localStorage), поэтому
для тестов, которые что-то меняют, он создаётся заново (function).

Скриншот при падении теста делает хук pytest_runtest_makereport (в конце файла).
"""
import logging
import os
import re
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.event_firing_webdriver import EventFiringWebDriver

from pages.login_page import LoginPage
from utils.logger_config import configure_logger
from utils.selenium_listener import SeleniumEventListener

logger = logging.getLogger(__name__)

SITE_URL = "https://ilcarro.web.app/"
SCREENSHOTS_DIR = Path(__file__).resolve().parent / "screenshots"


# ======================================================================
# scope="session" - один раз за запуск
# ======================================================================
@pytest.fixture(scope="session", autouse=True)
def logging_setup():
    """Настроить логирование до первого теста.

    autouse=True - фикстура подключается сама, тестам не нужно её просить.
    """
    log_path = configure_logger()
    logger.info("Лог-файл: %s", log_path)
    yield log_path
    logger.info("Запуск тестов завершён")


@pytest.fixture(scope="session")
def chrome_options():
    """Опции Chrome - одинаковые для всех браузеров, создаём один раз.

    ILCARRO_HEADLESS=1 - запуск без окна (удобно для полного прогона).
    """
    options = webdriver.ChromeOptions()
    if os.getenv("ILCARRO_HEADLESS") == "1":
        options.add_argument("--headless=new")
    # Фиксированный размер окна: в headless maximize_window() не работает,
    # а от размера зависит вёрстка (и попадают ли элементы на экран)
    options.add_argument("--window-size=1400,1000")
    return options


@pytest.fixture(scope="session")
def credentials():
    """Email и пароль из переменных окружения.

    Репозиторий публичный, поэтому в коде их хранить нельзя.
    Нет переменных - тест пропускается (skip), а не падает.
    scope="session": переменные окружения за время запуска не меняются.
    """
    email = os.getenv("ILCARRO_EMAIL")
    password = os.getenv("ILCARRO_PASSWORD")
    if not email or not password:
        pytest.skip("Set ILCARRO_EMAIL and ILCARRO_PASSWORD environment variables")
    return email, password


# ======================================================================
# scope="module" - один раз на файл с тестами
# ======================================================================
@pytest.fixture(scope="module", autouse=True)
def site_available(request):
    """Перед тестами модуля проверить, что сайт отвечает.

    30.11.2026 сайт отдавал "509 Quota Exceeded". Если хостинг снова лёг,
    все тесты модуля пропускаются с понятной причиной вместо десятка
    одинаковых TimeoutException. Это обычный HTTP-запрос, без браузера.
    """
    try:
        with urllib.request.urlopen(SITE_URL, timeout=15) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except urllib.error.URLError as error:
        pytest.skip(f"{SITE_URL} недоступен: {error.reason}")
    logger.info("[%s] %s ответил HTTP %s", request.module.__name__, SITE_URL, status)
    if status >= 500:
        pytest.skip(f"{SITE_URL} ответил HTTP {status}")


# ======================================================================
# Создание браузера (общая функция для фикстур function и class)
# ======================================================================
def _start_browser(options):
    """Запустить Chrome и обернуть его в EventFiringWebDriver.

    Все вызовы идут через обёртку, а она сообщает о них SeleniumEventListener
    (тот пишет в лог). Для теста обёртка выглядит как обычный driver.
    """
    logger.info("Запуск Chrome")
    raw_driver = webdriver.Chrome(options=options)
    return EventFiringWebDriver(raw_driver, SeleniumEventListener())


# ======================================================================
# scope="function" - новый браузер для каждого теста
# ======================================================================
@pytest.fixture
def driver(request, chrome_options):
    """Браузер для одного теста: до yield - подготовка, после - закрытие.

    scope по умолчанию - function: каждый тест начинает с чистого браузера,
    поэтому падение одного теста не ломает следующие.
    """
    driver = _start_browser(chrome_options)
    # Запоминаем драйвер в самом тесте (item): по нему хук сделает скриншот,
    # даже если упала другая фикстура (например, вход), а не сам тест
    request.node.screenshot_driver = driver
    try:
        yield driver
    finally:
        # Выполнится, даже если тест упал
        logger.info("Закрытие Chrome")
        driver.quit()


@pytest.fixture
def logged_in_driver(credentials, driver):
    """Браузер, в котором уже выполнен вход (предусловие для тестов с аккаунтом).

    credentials стоит первым: без переменных окружения тест пропускается
    ещё до запуска браузера.
    """
    email, password = credentials
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login(email, password)
    assert login_page.get_success_message() == "Logged in success", "Вход не выполнен"
    login_page.close_dialog()
    logger.info("Пользователь вошёл в аккаунт")
    return driver


# ======================================================================
# scope="class" - один браузер на класс тестов
# ======================================================================
@pytest.fixture(scope="class")
def class_driver(chrome_options):
    """Общий браузер для класса тестов, которые ничего не меняют на сайте
    (проверки валидации формы без входа и без отправки).

    Запуск Chrome - самая медленная часть теста (несколько секунд),
    а здесь тестам достаточно перед каждой проверкой заново открыть страницу.
    """
    driver = _start_browser(chrome_options)
    try:
        yield driver
    finally:
        logger.info("Закрытие Chrome (class)")
        driver.quit()


# ======================================================================
# function + autouse - лог начала и конца каждого теста
# ======================================================================
@pytest.fixture(autouse=True)
def log_test_boundaries(request):
    logger.info("===== START %s", request.node.nodeid)
    yield
    logger.info("===== END   %s", request.node.nodeid)


# ======================================================================
# Скриншот при падении теста
# ======================================================================
def _find_driver(item):
    """Драйвер текущего теста: из фикстур теста или запомненный фикстурой driver."""
    for value in getattr(item, "funcargs", {}).values():
        if isinstance(value, (WebDriver, EventFiringWebDriver)):
            return value
    return getattr(item, "screenshot_driver", None)


def _save_screenshot(item, driver):
    SCREENSHOTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    # В имени параметризованного теста есть [ ] и другие символы,
    # недопустимые в именах файлов Windows - заменяем их на "_"
    safe_name = re.sub(r"[^\w.-]", "_", item.name)
    path = SCREENSHOTS_DIR / f"{safe_name}_{timestamp}.png"
    try:
        if driver.save_screenshot(str(path)):
            logger.error("Скриншот сохранён: %s", path)
    except Exception as error:  # браузер мог уже "умереть" - скриншот не должен ронять запуск
        logger.error("Не удалось сохранить скриншот: %s", error)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук pytest: вызывается после каждой фазы теста (setup, call, teardown).

    hookwrapper=True: код до yield выполняется до стандартной реализации,
    после yield - когда отчёт (report) уже готов. Из отчёта узнаём, упала ли фаза.
    Фикстуры к этому моменту ещё не закрыты (teardown идёт позже),
    поэтому браузер жив и скриншот показывает страницу в момент падения.
    """
    outcome = yield
    report = outcome.get_result()
    # rep_setup / rep_call / rep_teardown - пригодятся фикстурам через request.node
    setattr(item, "rep_" + report.when, report)

    if report.when == "call":
        logger.info("RESULT %s: %s", report.outcome.upper(), item.nodeid)

    # Падение в setup (например, не удался вход) или в самом тесте.
    # xfail (ожидаемое падение) pytest помечает как skipped - скриншот не нужен.
    if report.failed and report.when in ("setup", "call"):
        logger.error("FAILED (%s): %s", report.when, item.nodeid)
        driver = _find_driver(item)
        if driver is not None:
            _save_screenshot(item, driver)
