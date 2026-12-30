# QA_89M_IlCarro

Selenium (Python) project for IlCarro — car rental site <https://ilcarro.web.app/>
(mirror: <https://ilcarro-1578153671498.web.app/>).

## Homework

- HW 30.11.2026: locators for the login scenario (Log in link, Email, Password,
  Y'alla! button, success dialog, Ok, Logout).
  Code: [`locators/login_locators.py`](locators/login_locators.py)
- HW 02.12.2026: `LoginPage` (Page Object Model) and a positive login test that asserts
  the Logout link (the site's equivalent of "Sign out") is displayed.
  Code: [`pages/login_page.py`](pages/login_page.py), [`tests/test_login.py`](tests/test_login.py)
- HW 17.12.2026: "Let the car work" (add car) Page Object and tests, logging to console and
  file, Selenium Event Listener (`EventFiringWebDriver`), fixtures with session/module/class/function
  scopes, automatic screenshots of failed tests. The site has no "delete car" feature in the UI.
  Adding a car is currently blocked on the site itself: Google Places autocomplete for Location
  does not load (Google Cloud billing), so the positive test is marked `xfail`.
  Code: [`pages/add_car_page.py`](pages/add_car_page.py), [`models/car.py`](models/car.py),
  [`tests/test_add_car.py`](tests/test_add_car.py), [`conftest.py`](conftest.py),
  [`utils/logger_config.py`](utils/logger_config.py), [`utils/selenium_listener.py`](utils/selenium_listener.py)
- HW 30.12.2026: boundary values of the add car form and precise `xfail` (teacher feedback).
  Year, Seats, Price, registration number and About are checked on both sides of each limit; required
  fields are checked empty. Known site defects are `xfail` with their own reason, `raises` and
  `strict=True`. The broken Google Places is recognised by its error window
  (`GooglePlacesUnavailableError`), so other timeouts are no longer hidden.
  Code: [`tests/test_add_car.py`](tests/test_add_car.py), [`pages/add_car_page.py`](pages/add_car_page.py)

## Run

```bash
pip install -r requirements.txt
python locators/login_locators.py
```

Login test (PowerShell). Credentials are read from environment variables;
without them the test is skipped:

```powershell
$env:ILCARRO_EMAIL = "<your email>"
$env:ILCARRO_PASSWORD = "<your password>"
python -m pytest tests/test_login.py -v
```

All tests (logs go to `logs/`, screenshots of failed tests to `screenshots/`;
both folders are ignored by git). Tests that need an account are skipped without
the environment variables above. `ILCARRO_HEADLESS=1` runs Chrome without a window:

```powershell
python -m pytest -v
python -m pytest -v -rxXs   # with reasons of xfail / xpass / skip
$env:ILCARRO_HEADLESS = "1"; python -m pytest tests/test_add_car.py -v
```
