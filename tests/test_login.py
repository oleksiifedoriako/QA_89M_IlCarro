"""HW 02.12.2026 - позитивный тест входа на IlCarro.

Запуск (PowerShell), сначала задать переменные окружения
ILCARRO_EMAIL и ILCARRO_PASSWORD:
    python -m pytest tests/test_login.py -v
"""
from pages.login_page import LoginPage


# credentials стоит перед driver: если переменных нет, тест пропускается
# ещё до запуска браузера
def test_login_positive(credentials, driver):
    email, password = credentials
    login_page = LoginPage(driver)

    login_page.open()
    login_page.login(email, password)

    # Проверяем текст: после регистрации окно такое же, но сообщение другое
    assert login_page.get_success_message() == "Logged in success"
    login_page.close_dialog()

    # В задании - кнопка "Sign out". На IlCarro такой кнопки нет,
    # её роль играет ссылка "Logout" в шапке (видна только после входа)
    assert login_page.is_logout_displayed(), "Ссылка Logout не отображается после входа"
