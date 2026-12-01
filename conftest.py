# -*- coding: utf-8 -*-
"""Общие фикстуры и хуки автотестов color16.ru.

- сайт         — перед прогоном проверяется доступность сайта; если сервер
                 отдаёт ошибку (например, не отвечает БД), все тесты
                 помечаются skip с одной понятной причиной, а не сыплются
                 десятками TimeoutException;
- browser      — экземпляр Chrome (headless по умолчанию, COLOR16_HEADLESS=0 — с окном);
- sms_code     — эталонный код из SMS (тестовая среда); без него SMS-сценарии skip;
- real_account — гейт позитивных сценариев входа: нужна реальная тестовая учётка;
- mutating     — предохранитель для сценариев, изменяющих данные сайта.
При падении теста автоматически сохраняется скриншот в каталог screenshots/.
"""
import os
import ssl
import urllib.error
import urllib.request
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import config


# ── проверка доступности сайта перед прогоном ──

def _site_available():
    """(True, '') если сайт отвечает как сайт; иначе (False, причина)."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        config.BASE_URL + "/",
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/126.0 Safari/537.36",
            "Accept-Language": "ru,ru-RU;q=0.9",
        })
    try:
        with urllib.request.urlopen(req, timeout=25, context=ctx) as resp:
            body = resp.read(65536).decode("utf-8", "ignore")
            code = resp.getcode()
    except urllib.error.HTTPError as e:
        return False, ("сервер %s отвечает HTTP %s (страницы сайта нет)"
                       % (config.BASE_URL, e.code))
    except Exception as e:  # соединение не прошло вовсе
        return False, ("сайт %s не отвечает (%s: %s)"
                       % (config.BASE_URL, e.__class__.__name__, e))
    markers = ("ConnectionException", "Mysql connect error", "Bitrix\\Main\\DB")
    if code >= 400 or any(m in body for m in markers):
        return False, ("сервер %s отвечает HTTP %s, но отдаёт ошибку "
                       "вместо сайта (не отвечает база данных)"
                       % (config.BASE_URL, code))
    return True, ""


def pytest_collection_modifyitems(config, items):
    """Один понятный skip вместо десятков красных ошибок, если сайт лежит.

    Параметр config здесь — объект pytest, поэтому проектный модуль
    импортируется локально под другим именем.
    """
    import config as site_config

    if config.option.collectonly or not items:
        return
    ok, reason = _site_available()
    if ok:
        return
    print("\n" + "=" * 78)
    print("ПРОВЕРКА ДОСТУПНОСТИ САЙТА: ТЕСТЫ НЕ ВЫПОЛНЯЛИСЬ")
    print("Причина: %s" % reason)
    print("Откройте %s в браузере и убедитесь, что сайт работает; "
          "затем запустите тесты снова." % site_config.BASE_URL)
    print("=" * 78)
    skip = pytest.mark.skip(reason="сайт недоступен: %s" % reason)
    for item in items:
        item.add_marker(skip)


@pytest.fixture(scope="session")
def base_url():
    return config.BASE_URL


@pytest.fixture
def browser(request):
    options = Options()
    if config.HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--lang=ru")
    options.set_capability("acceptInsecureCerts", True)

    driver = webdriver.Chrome(options=options)  # Selenium Manager сам ставит драйвер
    driver.implicitly_wait(0)
    driver.set_window_size(1440, 900)
    yield driver
    driver.quit()


@pytest.fixture
def sms_code():
    """Эталонный код SMS для тестовой среды (ТК-А01, ТК-А07, ТК-А08)."""
    if not config.SMS_CODE:
        pytest.skip("Сценарий требует код из SMS: задайте COLOR16_SMS_CODE "
                    "(выполняется в тестовой среде)")
    return config.SMS_CODE


@pytest.fixture
def mutating():
    """Гейт для тестов, изменяющих данные сайта (регистрация, блокировка, заказ)."""
    if not config.RUN_MUTATING:
        pytest.skip("Сценарий изменяет данные сайта; включите COLOR16_RUN_MUTATING=1 "
                    "или выполняйте его на тестовой среде")


@pytest.fixture
def real_account():
    """Гейт для сценариев с положительным входом: нужна реальная учётка.

    Пока COLOR16_LOGIN_EMAIL не задан (остался пример-плейсхолдер example.com),
    позитивные сценарии входа не могут пройти на рабочем сайте — skip.
    """
    if "example.com" in config.LOGIN_EMAIL or not config.LOGIN_PASSWORD:
        pytest.skip("нужна реальная тестовая учётная запись: задайте переменные "
                    "COLOR16_LOGIN_EMAIL и COLOR16_LOGIN_PASSWORD")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Скриншот браузера при падении шага теста."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        browser = item.funcargs.get("browser")
        if browser is not None:
            os.makedirs("screenshots", exist_ok=True)
            name = "%s_%s.png" % (
                item.name.replace("/", "_").replace("[", "_").replace("]", ""),
                datetime.now().strftime("%H%M%S"))
            try:
                browser.save_screenshot(os.path.join("screenshots", name))
            except Exception:
                pass  # браузер уже закрыт — скриншот невозможен
