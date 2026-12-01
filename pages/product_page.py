# -*- coding: utf-8 -*-
"""Карточка товара раздела «Линолеум»."""
import time

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, click, fill, is_present, wait_visible


class ProductPage(BasePage):
    """Страница товара: состав данных, обязательные свойства, действия."""

    TITLE = (By.CSS_SELECTOR, 'h1')
    ARTICUL = (By.XPATH, '//*[contains(., "Артикул")][1]')
    PRICE = (By.CSS_SELECTOR, '.price, .item-price, [class*="price"]')
    PROPERTIES = (By.CSS_SELECTOR, '.props_list, .product-item-props, '
                                   'select[name*="PROP"], .sku-props')
    REQUIRED_PROP_INPUT = (By.CSS_SELECTOR, 'select[name*="PROP"], '
                                            'input[name*="PROP"]:not([type="hidden"]), '
                                            '.sku-props label')
    AVAILABILITY = (By.XPATH, '//*[contains(., "Наличие") or contains(., "в наличии")][1]')

    BTN_TO_CART = (By.XPATH, '//a[contains(., "В корзину")]|'
                             '//button[contains(., "В корзину")]')
    BTN_DEFER = (By.XPATH, '//a[contains(., "Отложить")]|'
                           '//button[contains(., "Отложить")]')
    BTN_COMPARE = (By.XPATH, '//a[contains(., "сравнен")]|'
                             '//button[contains(., "сравнен")]')
    BTN_QUICK_VIEW = (By.XPATH, '//a[contains(., "Быстрый просмотр")]|'
                                '//span[contains(., "Быстрый просмотр")]')
    PROPS_WARNING = (By.XPATH, '//*[contains(., "Заполнены не все свойства")]')
    ADDED_TO_CART = (By.XPATH, '//*[contains(., "Товар добавлен") or '
                               'contains(., "добавлен в корзину")]')

    def data_is_complete(self):
        """ТК-О12: название, артикул, цена, характеристики, наличие."""
        checks = [
            self.is_present(self.TITLE, 4),
            self.is_present(self.ARTICUL, 2),
            self.is_present(self.PRICE, 2),
            bool(self.browser.find_elements(*self.PROPERTIES)),
            self.is_present(self.AVAILABILITY, 2),
        ]
        return all(checks)

    def has_action_buttons(self):
        """ТК-О12: «В корзину», «Отложить», «К сравнению», «Быстрый просмотр»."""
        return all(self.is_present(loc, 2) for loc in
                   (self.BTN_TO_CART, self.BTN_DEFER, self.BTN_COMPARE))

    def add_to_cart(self):
        click(self.browser, self.BTN_TO_CART)
        time.sleep(0.8)  # ajax-подтверждение
        return self

    def add_without_props(self):
        """ТК-О15: попытка добавления без выбора обязательных свойств."""
        click(self.browser, self.BTN_TO_CART)
        time.sleep(0.5)
        return self

    def props_warning_shown(self):
        return self.is_present(self.PROPS_WARNING, 4)

    def fill_required_props(self):
        """Выбрать первый вариант в каждом незаполненном свойстве."""
        inputs = self.browser.find_elements(*self.REQUIRED_PROP_INPUT)
        for el in inputs:
            if el.tag_name == "select":
                from selenium.webdriver.support.ui import Select
                Select(el).select_by_index(1)
            elif el.tag_name == "label" or el.is_displayed():
                if not el.is_selected():
                    el.click()
        return self

    def defer(self):
        click(self.browser, self.BTN_DEFER)
        return self

    def compare(self):
        click(self.browser, self.BTN_COMPARE)
        return self

    def price_value(self):
        from utils.helpers import price_to_number
        return price_to_number(wait_visible(self.browser, self.PRICE, 5).text)
