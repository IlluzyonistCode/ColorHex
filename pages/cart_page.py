# -*- coding: utf-8 -*-
"""Корзина /basket/ и оформление заказа (ТК-О14–ТК-О20)."""
import time

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, click, fill, is_present, wait_visible


class CartPage(BasePage):
    path = "/basket/"

    ITEMS = (By.CSS_SELECTOR, '.basket-items tr, .basket_item, table tbody tr')
    QTY_INPUT = (By.CSS_SELECTOR, 'input[name*="QUANTITY"], input[type="number"]')
    BTN_DELETE = (By.XPATH, '//a[contains(., "Удалить")]|'
                            '//span[contains(., "Удалить")]|'
                            '//*[@title="Удалить"]')
    TOTAL = (By.CSS_SELECTOR, '.all-col, .sum, [class*="total"], tfoot')
    EMPTY_MESSAGE = (By.XPATH, '//*[contains(., "Корзина пуста") or '
                               'contains(., "пуста")]')
    BTN_CHECKOUT = (By.XPATH, '//a[contains(., "Оформить заказ")]|'
                              '//button[contains(., "Оформить заказ")]|'
                              '//input[@value="Оформить заказ"]')
    BTN_CONTINUE_SHOPPING = (By.XPATH, '//a[contains(., "Продолжить покупки")]')
    TAB_DEFERRED = (By.XPATH, '//a[contains(., "Отложенные")]|'
                              '//*[contains(., "Отложенные")]')
    BTN_MOVE_TO_CART = (By.XPATH, '//a[contains(., "В корзину")]|'
                                  '//button[contains(., "В корзину")]')

    # ── шаг оформления заказа ──
    ORDER_NAME = (By.CSS_SELECTOR, 'input[name*="FIO"], input[name*="NAME"], '
                                   'input[placeholder*="ФИО"]')
    ORDER_PHONE = (By.CSS_SELECTOR, 'input[type="tel"], input[name*="PHONE"], '
                                    'input[placeholder*="телефон" i]')
    ORDER_ADDRESS = (By.CSS_SELECTOR, 'input[name*="ADDRESS"], '
                                      'input[placeholder*="адрес" i], '
                                      'textarea[name*="ADDRESS"]')
    ORDER_COMMENT = (By.CSS_SELECTOR, 'textarea[name*="COMMENT"], '
                                      'textarea[placeholder*="коммент" i]')
    ORDER_CONFIRM = (By.XPATH, '//button[contains(., "Оформить")]|'
                               '//input[@value="Оформить"]|'
                               '//button[contains(., "Подтвердить")]')
    ORDER_SUCCESS = (By.XPATH, '//*[contains(., "Заказ оформлен") or '
                               'contains(., "номер заказа") or '
                               'contains(., "Спасибо за заказ")]')
    MANAGER_NOTE = (By.XPATH, '//*[contains(., "менеджер") or contains(., "свяжетс")]')

    # ── корзина ──

    def items_count(self):
        return len([i for i in self.browser.find_elements(*self.ITEMS) if i.is_displayed()])

    def total_value(self):
        from utils.helpers import price_to_number
        el = wait_visible(self.browser, self.TOTAL, 6)
        return price_to_number(el.text)

    def set_quantity(self, value):
        box = wait_visible(self.browser, self.QTY_INPUT, 6)
        box.clear()
        box.send_keys(str(value))
        time.sleep(0.8)  # пересчёт суммы
        return self

    def delete_position(self):
        click(self.browser, self.BTN_DELETE)
        time.sleep(0.8)
        return self

    def is_empty_message(self):
        return self.is_present(self.EMPTY_MESSAGE, 5)

    def checkout_click(self):
        if self.is_present(self.BTN_CHECKOUT, 5):
            click(self.browser, self.BTN_CHECKOUT)
        return self

    def continue_shopping_click(self):
        click(self.browser, self.BTN_CONTINUE_SHOPPING)
        return self

    def open_deferred(self):
        click(self.browser, self.TAB_DEFERRED)
        return self

    def move_deferred_to_cart(self):
        click(self.browser, self.BTN_MOVE_TO_CART)
        return self

    # ── оформление заказа ──

    def submit_order(self, name="", phone="", address="", comment=""):
        """ТК-О19/ТК-О20: заполнение контактных данных и подтверждение."""
        fill(self.browser, self.ORDER_NAME, name)
        fill(self.browser, self.ORDER_PHONE, phone)
        if address:
            fill(self.browser, self.ORDER_ADDRESS, address)
        if comment:
            fill(self.browser, self.ORDER_COMMENT, comment)
        click(self.browser, self.ORDER_CONFIRM)
        time.sleep(1)
        return self

    def order_success(self):
        return self.is_present(self.ORDER_SUCCESS, 6)

    def manager_note_shown(self):
        return self.is_present(self.MANAGER_NOTE, 4)
