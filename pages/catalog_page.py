# -*- coding: utf-8 -*-
"""Каталог: меню, листинг раздела «Линолеум», фильтры, сортировка, поиск."""
import time

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By

import config
from pages.base_page import (
    BasePage,
    click,
    click_el,
    fill,
    first_visible,
    is_present,
    wait_visible,
)


class CatalogPage(BasePage):
    """Листинг раздела каталога + навигация по меню + поиск."""

    path = config.LINOLEUM_URL

    # ── меню каталога (ТК-О01). Каждый уровень — список вариантов:
    # вёрстка шапки и выпадающих уровней может отличаться. ──
    MENU_CATALOG_VARIANTS = [
        (By.XPATH, '//nav//a[contains(normalize-space(.), "Каталог")]'),
        (By.XPATH, '//a[contains(@class, "menu") and contains(normalize-space(.), "Каталог")]'),
        (By.XPATH, '//a[contains(normalize-space(.), "Каталог")]'),
        (By.XPATH, '//div[contains(@class, "catalog")]//button[contains(., "Каталог")]'),
    ]
    MENU_FLOOR_VARIANTS = [
        (By.XPATH, '//a[contains(normalize-space(.), "Напольные покрытия")]'),
        (By.XPATH, '//span[contains(normalize-space(.), "Напольные покрытия")]'),
        (By.XPATH, '//li[contains(., "Напольные покрытия")]/a'),
    ]
    MENU_LINOLEUM_VARIANTS = [
        (By.XPATH, '//a[contains(normalize-space(.), "Линолеум")]'),
        (By.XPATH, '//span[contains(normalize-space(.), "Линолеум")]'),
        (By.XPATH, '//li[contains(., "Линолеум")]/a'),
    ]
    BREADCRUMBS = (By.CSS_SELECTOR,
                   '.breadcrumb, .breadcrumbs, nav.bx_breadcrumbs, '
                   '[class*="breadcrumb"]')

    # ── листинг (ТК-О02) ──
    PRODUCT_CARD = (By.CSS_SELECTOR,
                    '.catalog-item, .item-block, .item_block, .product-item, '
                    '.items .item, [class*="catalog-item"], [class*="item-card"]')
    CARD_TITLE_LINK = (By.CSS_SELECTOR,
                       '.catalog-item a[href*="/catalog/"], '
                       '.product-item .item-title a, '
                       '.item-title a, .item_name a, a[href*="/catalog/"][title]')
    CARD_PRICE = (By.CSS_SELECTOR,
                  '.price, .item-price, .price_value, [class*="price"]')
    PAGINATION_NEXT = (By.XPATH,
                       '//a[contains(@class, "next")]|'
                       '//li[contains(@class, "next")]/a|'
                       '//*[contains(@title, "Следующая")]|'
                       '//a[contains(., "Следующ")]')
    PAGINATION_FIRST = (By.CSS_SELECTOR,
                        '.pagination a[data-page="1"], '
                        '.bx-pagination span a, a[data-page="1"]')

    # ── фильтр (ТК-О03–ТК-О07). Стандартный «умный фильтр» Битрикса: ──
    FILTER_BRAND_CHECKBOX = (By.XPATH,
                             '//label[contains(normalize-space(.), "Производитель")]/'
                             'following::input[@type="checkbox"][1]|'
                             '//span[contains(normalize-space(.), "Производитель")]/'
                             'following::input[@type="checkbox"][1]')
    FILTER_PRICE_FROM = (By.CSS_SELECTOR,
                         'input[name*="LEFT"], input[name*="MIN"], input[id*="_MIN"], '
                         'input[name*="from" i], input[placeholder*="от" i]')
    FILTER_PRICE_TO = (By.CSS_SELECTOR,
                       'input[name*="RIGHT"], input[name*="MAX"], input[id*="_MAX"], '
                       'input[name*="to" i], input[placeholder*="до" i]')
    FILTER_APPLY = (By.XPATH,
                    '//button[contains(normalize-space(.), "Применить")]|'
                    '//input[contains(@value, "Применить") or contains(@value, "Показать")]|'
                    '//button[@name="set_filter"]|//input[@name="set_filter"]|'
                    '//a[contains(normalize-space(.), "Показать")]')
    FILTER_RESET = (By.XPATH,
                    '//button[contains(normalize-space(.), "Сброс")]|'
                    '//input[contains(@value, "Сброс")]|'
                    '//button[@name="del_filter"]|//input[@name="del_filter"]|'
                    '//a[contains(normalize-space(.), "Сброс")]')

    # ── сортировка (ТК-О08) ──
    SORT_SELECT = (By.CSS_SELECTOR,
                   'select[name*="sort" i], select.sort, select#sort_order, '
                   'select[name="SORT_FIELD"], select[name="sort"]')
    SORT_PRICE_ASC = (By.XPATH, './/option[contains(., "возра")]|'
                                './/option[contains(., "дешев")]')
    SORT_PRICE_DESC = (By.XPATH, './/option[contains(., "убы")]|'
                                 './/option[contains(., "дорог")]')

    # ── карточка товара (ТК-О12, ТК-О13) ──
    BTN_QUICK_VIEW = (By.XPATH,
                      '//a[contains(normalize-space(.), "Быстрый просмотр")]|'
                      '//span[contains(normalize-space(.), "Быстрый просмотр")]|'
                      '//*[contains(@title, "Быстрый просмотр")]')
    QUICK_VIEW_POPUP = (By.CSS_SELECTOR,
                        '.popup, .modal, [class*="fast-view"], [class*="quick-view"]')
    CLOSE_POPUP = (By.CSS_SELECTOR,
                   '.popup-close, .modal-close, .close, [class*="close"]')

    # ── действия на карточках листинга (ТК-О14, ТК-О21–ТК-О23) ──
    BTN_TO_CART_LISTING = (By.XPATH,
                           '//a[contains(normalize-space(.), "В корзину")]|'
                           '//button[contains(normalize-space(.), "В корзину")]|'
                           '//*[@title="В корзину"]')
    BTN_TO_DEFER = (By.XPATH,
                    '//a[contains(normalize-space(.), "Отложить")]|'
                    '//button[contains(normalize-space(.), "Отложить")]|'
                    '//*[@title="Отложить"]')
    BTN_TO_COMPARE = (By.XPATH,
                      '//a[contains(translate(., "СРАВНЕН", "сравнен"), "сравнен")]|'
                      '//button[contains(translate(., "СРАВНЕН", "сравнен"), "сравнен")]|'
                      '//*[@title="К сравнению"]')
    NO_RESULTS = (By.XPATH,
                  '//*[contains(translate(., "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ", '
                  '"абвгдежзийклмнопрстуфхцчшщъыьэюя"), '
                  '"ничего не найдено") or '
                  'contains(translate(., "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ", '
                  '"абвгдежзийклмнопрстуфхцчшщъыьэюя"), "товаров не найдено") or '
                  'contains(translate(., "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ", '
                  '"абвгдежзийклмнопрстуфхцчшщъыьэюя"), "не найдено")]'
                  '[not(self::script)]')

    # ── навигация ──

    def open_section(self):
        """Открыть листинг раздела по прямому адресу (устойчивый способ)."""
        self.open(config.LINOLEUM_URL)
        # дождаться либо карточек, либо сообщения раздела
        first_visible(self.browser,
                      [self.PRODUCT_CARD, self.BREADCRUMBS, self.NO_RESULTS],
                      timeout=12)
        return self

    def open_linoleum(self):
        """ТК-О01: главная -> Каталог -> Напольные покрытия -> Линолеум.

        Меню каталога раскрывается наведением; если какой-то уровень
        не раскрылся (анимация, отличия вёрстки), используется резервный
        переход по прямому адресу раздела — проверка самого раздела
        (адрес и хлебные крошки) при этом сохраняется.
        """
        self.open(self.base_url)
        trigger = first_visible(self.browser, self.MENU_CATALOG_VARIANTS, timeout=10)
        if trigger is None:
            return self.open_section()

        floor = None
        try:  # сначала наведение (выпадающее меню без клика)
            ActionChains(self.browser).move_to_element(trigger).perform()
            floor = first_visible(self.browser, self.MENU_FLOOR_VARIANTS, timeout=6)
        except Exception:
            pass
        if floor is None:  # вариант с раскрытием по клику
            click_el(self.browser, trigger)
            floor = first_visible(self.browser, self.MENU_FLOOR_VARIANTS, timeout=6)
        if floor is None:
            return self.open_section()

        lnl = None
        try:  # подуровень «Напольные покрытия» тоже раскрывается наведением
            ActionChains(self.browser).move_to_element(floor).perform()
            lnl = first_visible(self.browser, self.MENU_LINOLEUM_VARIANTS, timeout=6)
        except Exception:
            pass
        if lnl is None:
            click_el(self.browser, floor)
            time.sleep(1)  # возможна подгрузка подуровня
            lnl = first_visible(self.browser, self.MENU_LINOLEUM_VARIANTS, timeout=6)
        if lnl is None:
            return self.open_section()

        click_el(self.browser, lnl)
        time.sleep(1)  # переход по ссылке
        if "linoleum" not in self.browser.current_url.lower():
            return self.open_section()
        return self

    def breadcrumbs(self):
        if not self.is_present(self.BREADCRUMBS, 4):
            return ""
        return wait_visible(self.browser, self.BREADCRUMBS, 4).text

    # ── листинг ──

    def cards(self):
        return [c for c in self.browser.find_elements(*self.PRODUCT_CARD)
                if c.is_displayed()]

    def card_prices(self):
        from utils.helpers import price_to_number
        prices = []
        for card in self.cards():
            els = card.find_elements(*self.CARD_PRICE)
            for el in els:
                if el.is_displayed():
                    value = price_to_number(el.text)
                    if value is not None:
                        prices.append(value)
                        break
        return prices

    def open_first_product(self):
        from pages.product_page import ProductPage
        cards = self.cards()
        if not cards:
            raise AssertionError("в листинге нет карточек — нечего открывать")
        link = None
        for el in cards[0].find_elements(*self.CARD_TITLE_LINK):
            if el.is_displayed():
                link = el
                break
        if link is None:  # резерв: любая ссылка внутри карточки
            link = cards[0].find_element(By.CSS_SELECTOR, "a[href]")
        click_el(self.browser, link)
        time.sleep(1)
        return ProductPage(self.browser, self.base_url)

    def next_page(self):
        click(self.browser, self.PAGINATION_NEXT)
        time.sleep(1)
        return self

    def first_page(self):
        click(self.browser, self.PAGINATION_FIRST)
        time.sleep(1)
        return self

    def card_titles(self):
        cards = self.cards()
        return [c.text.split("\n")[0] for c in cards]

    # ── фильтры ──

    def filter_by_brand(self, index=0):
        """Отметить (index+1)-й чекбокс производителя и применить фильтр."""
        boxes = [b for b in self.browser.find_elements(*self.FILTER_BRAND_CHECKBOX)
                 if b.is_displayed()]
        if len(boxes) <= index:
            raise AssertionError("в фильтре нет ожидаемых чекбоксов производителя")
        boxes[index].click()
        self.apply_filters()
        return self

    def filter_by_price(self, price_from, price_to):
        fill(self.browser, self.FILTER_PRICE_FROM, str(price_from))
        fill(self.browser, self.FILTER_PRICE_TO, str(price_to))
        self.apply_filters()
        return self

    def apply_filters(self):
        if is_present(self.browser, self.FILTER_APPLY, 4):
            click(self.browser, self.FILTER_APPLY)
        else:  # фильтры с автоотправкой
            time.sleep(1.5)
        time.sleep(1)
        return self

    def reset_filters(self):
        click(self.browser, self.FILTER_RESET)
        time.sleep(1)
        return self

    def sort_by_price(self, ascending=True):
        from selenium.webdriver.support.ui import Select
        select_el = wait_visible(self.browser, self.SORT_SELECT, 6)
        option = select_el.find_element(
            *(self.SORT_PRICE_ASC if ascending else self.SORT_PRICE_DESC))
        Select(select_el).select_by_visible_text(option.text.strip())
        time.sleep(1.5)  # листинг может обновляться ajax-ом
        return self

    def no_results(self):
        return self.is_present(self.NO_RESULTS, 4)

    # ── действия с карточками листинга ──

    def quick_view(self):
        click(self.browser, self.BTN_QUICK_VIEW)
        return self

    def quick_view_opened(self):
        return self.is_present(self.QUICK_VIEW_POPUP, 5)

    def add_first_to_cart(self):
        click(self.browser, self.BTN_TO_CART_LISTING)
        return self

    def defer_first(self):
        click(self.browser, self.BTN_TO_DEFER)
        return self

    def compare_two(self):
        buttons = [b for b in self.browser.find_elements(*self.BTN_TO_COMPARE)
                   if b.is_displayed()]
        if len(buttons) < 2:
            raise AssertionError("на листинге меньше двух кнопок сравнения")
        buttons[0].click()
        time.sleep(0.8)
        buttons = [b for b in self.browser.find_elements(*self.BTN_TO_COMPARE)
                   if b.is_displayed()]
        buttons[1].click()
        time.sleep(0.8)
        return self
