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
