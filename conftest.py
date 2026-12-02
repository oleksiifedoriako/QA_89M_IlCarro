"""Общие фикстуры pytest: учётные данные и браузер."""
import os

import pytest
from selenium import webdriver


@pytest.fixture
def credentials():
    """Email и пароль из переменных окружения.

    Репозиторий публичный, поэтому в коде их хранить нельзя.
    Нет переменных - тест пропускается (skip), а не падает.
    """
    email = os.getenv("ILCARRO_EMAIL")
    password = os.getenv("ILCARRO_PASSWORD")
    if not email or not password:
        pytest.skip("Set ILCARRO_EMAIL and ILCARRO_PASSWORD environment variables")
    return email, password


@pytest.fixture
def driver():
    """Браузер Chrome: до yield - подготовка, после - закрытие."""
    driver = webdriver.Chrome()
    try:
        driver.maximize_window()
        yield driver
    finally:
        # Выполнится, даже если тест упал
        driver.quit()
