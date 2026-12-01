# -*- coding: utf-8 -*-
"""Базовая страница: общие действия WebDriver и шапка сайта.

Локаторы собраны под текущий DOM color16.ru (шаблон Аспро.Next).
Если сайт изменит вёрстку, править локаторы нужно только в page-объектах,
сами тесты остаются без изменений.
"""
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config


class Header:
    """Элементы шапки сайта (кнопка входа, кабинет, счётчики, поиск)."""

    BTN_ENTER = (By.XPATH,
                 '//a[contains(normalize-space(.), "Войти") or '
                 'contains(@class, "personal") or '
                 'contains(@title, "Войти") or '
                 'contains(@href, "/auth/")][1]')
    LINK_CABINET = (By.XPATH,
                    '//a[contains(normalize-space(.), "Мой кабинет") or '
                    'contains(normalize-space(.), "Личный кабинет") or '
                    'contains(@href, "/personal/")][1]')
    BTN_LOGOUT = (By.XPATH,
                  '//a[contains(normalize-space(.), "Выйти") or '
                  'contains(@href, "logout=yes") or '
                  'contains(@href, "action=logout")][1]')
    CART_COUNTER = (By.XPATH,
                    '//a[contains(@href, "basket")][1]'
                    '//*[contains(@class, "count") or contains(@class, "quantity")]')
    CART_LINK = (By.XPATH, '//a[contains(@href, "basket")][1]')
    DEFERRED_COUNTER = (By.XPATH,
                        '//a[contains(@href, "delayed") or '
                        'contains(@href, "deferred") or '
                        'contains(@href, "otlozh")]'
                        '//*[contains(@class, "count") or contains(@class, "quantity")]')
    DEFERRED_LINK = (By.XPATH,
                     '//a[contains(@href, "delayed") or '
                     'contains(@href, "deferred") or '
                     'contains(@href, "otlozh")][1]')
    COMPARE_COUNTER = (By.XPATH,
                       '//a[contains(@href, "compare")]'
                       '//*[contains(@class, "count") or contains(@class, "quantity")]')
    COMPARE_LINK = (By.XPATH, '//a[contains(@href, "compare")][1]')
    SEARCH_INPUT = (By.CSS_SELECTOR,
                    'input[type="text"][name="q"], input[name="search"], input[type="search"]')
    SEARCH_SUBMIT = (By.CSS_SELECTOR,
                     'button[type="submit"], input[type="submit"][name="s"]')

    def __init__(self, browser):
        self.browser = browser

    def counter(self, primary, fallback):
        """Значение счётчика шапки: сначала спан-счётчик, потом текст ссылки."""
        for loc in (primary, fallback):
            for _ in range(2):  # элемент может перерисоваться ajax-ом
                try:
                    el = self.browser.find_element(*loc)
                    digits = "".join(ch for ch in el.text if ch.isdigit())
                    return int(digits) if digits else 0
                except (NoSuchElementException, ValueError):
                    break
                except StaleElementReferenceException:
                    continue
        return 0

    def cart_count(self):
        return self.counter(Header.CART_COUNTER, Header.CART_LINK)

    def deferred_count(self):
        return self.counter(Header.DEFERRED_COUNTER, Header.DEFERRED_LINK)

    def compare_count(self):
        return self.counter(Header.COMPARE_COUNTER, Header.COMPARE_LINK)

    def open_auth(self):
        click(self.browser, Header.BTN_ENTER)
        return self

    def search(self, query):
        field = self.browser.find_element(*Header.SEARCH_INPUT)
        field.clear()
        field.send_keys(query)
        click(self.browser, Header.SEARCH_SUBMIT)
        from pages.catalog_page import CatalogPage  # результат — листинг поиска
        return CatalogPage(self.browser)


def click(browser, locator, timeout=None):
    """Клик по первому видимому элементу с явным ожиданием и JS-резервом."""
    el = wait_visible(browser, locator, timeout)
    click_el(browser, el)
    return el


def click_el(browser, el):
    """Клик по готовому WebElement: обычный, при блокировке — JS."""
    try:
        browser.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        el.click()
    except Exception:
        browser.execute_script("arguments[0].click();", el)
    return el


def first_visible(browser, locators, timeout=10):
    """Первый отображаемый элемент из списка локаторов (или None).

    В отличие от wait_visible не падает, если первый совпавший элемент
    скрыт (типовая ситуация: мобильное меню в DOM рядом с десктопным).
    """
    import time as _time
    end = _time.monotonic() + timeout
    while _time.monotonic() < end:
        for loc in locators:
            try:
                for el in browser.find_elements(*loc):
                    if el.is_displayed():
                        return el
            except StaleElementReferenceException:
                continue
        _time.sleep(0.4)
    return None


def wait_visible(browser, locator, timeout=None):
    timeout = timeout or config.EXPLICIT_WAIT
    return WebDriverWait(browser, timeout).until(
        EC.visibility_of_element_located(locator))


def wait_any_visible(browser, locators, timeout=None):
    """Первый видимый элемент из списка локаторов (или None)."""
    timeout = timeout or config.EXPLICIT_WAIT
    end = WebDriverWait(browser, 0)  # заглушка для консистентности API
    combined = [EC.visibility_of_element_located(loc) for loc in locators]
    try:
        return WebDriverWait(browser, timeout).until(EC.any_of(*combined))
    except TimeoutException:
        return None


def text_of(browser, locator, timeout=None):
    return wait_visible(browser, locator, timeout).text.strip()


def fill(browser, locator, value, timeout=None):
    el = wait_visible(browser, locator, timeout)
    el.clear()
    el.send_keys(value)
    return el


def is_present(browser, locator, timeout=3):
    """Есть ли элемент в DOM за отведённое время (мягкая проверка)."""
    try:
        WebDriverWait(browser, timeout).until(
            EC.presence_of_element_located(locator))
        return True
    except TimeoutException:
        return False


def error_texts(browser, timeout=3):
    """Все сообщения об ошибках/подсветки на странице (валидация форм)."""
    locators = [
        (By.CSS_SELECTOR, ".form-error, .error-text, .invalid-feedback"),
        (By.CSS_SELECTOR, ".alert.alert-danger, .alert-warning"),
    ]
    found = []
    for by, css in locators:
        for el in browser.find_elements(by, css):
            if el.is_displayed() and el.text.strip():
                found.append(el.text.strip())
    return found


class BasePage:
    """Общий предок всех страниц сайта."""

    path = "/"

    def __init__(self, browser, base_url=None):
        self.browser = browser
        self.base_url = base_url or config.BASE_URL
        self.header = Header(browser)

    def open(self, url=None):
        self.browser.get(url or (self.base_url + self.path))
        return self

    @property
    def url(self):
        return self.browser.current_url

    def is_present(self, locator, timeout=3):
        return is_present(self.browser, locator, timeout)

    def has_error(self, timeout=4):
        """Есть ли на странице сообщения валидации/ошибок."""
        return bool(error_texts(self.browser, timeout))

    def screenshot(self, name):
        import os
        os.makedirs("screenshots", exist_ok=True)
        self.browser.save_screenshot(os.path.join("screenshots", name + ".png"))
