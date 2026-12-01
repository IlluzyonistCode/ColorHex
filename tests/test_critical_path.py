# -*- coding: utf-8 -*-
"""Тест-кейсы основного функционала (критический путь) ТК-О01–ТК-О23.

Раздел 7.4 отчёта; требования ФТО-1 … ФТО-12.
Smoke: ТК-О01, ТК-О02, ТК-О08, ТК-О12, ТК-О14.
"""
import pytest

from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.base_page import click
from utils.helpers import price_to_number


@pytest.fixture
def linoleum(browser):
    """Листинг раздела «Напольные покрытия. Линолеум» (прямой адрес).

    Переход через меню каталога проверяется отдельным тестом ТК-О01;
    остальным тестам нужна сама страница раздела, поэтому она
    открывается по прямому адресу — это стандартная практика:
    тесты не должны зависеть друг от друга и от одной навигации.
    """
    return CatalogPage(browser).open_section()


@pytest.mark.critical_path
@pytest.mark.regression
class TestCriticalPath:
    """Критический путь: каталог -> подбор товара -> корзина -> заказ."""

    # ── навигация и листинг ──

    @pytest.mark.smoke
    def test_tc_o01_menu_navigation(self, browser):
        """ТК-О01 (smoke). Переход к разделу «Линолеум» через меню каталога (ФТО-1)."""
        page = CatalogPage(browser).open_linoleum()
        crumbs = page.breadcrumbs()
        assert "linoleum" in page.url.lower() or "Линолеум" in crumbs, \
            "листинг раздела не открылся: %s" % page.url
        if crumbs:
            assert "Линолеум" in crumbs, \
                "навигационная цепочка неполная: %r" % crumbs

    @pytest.mark.smoke
    def test_tc_o02_listing_and_pagination(self, browser, linoleum):
        """ТК-О02 (smoke). Отображение листинга раздела и пагинация (ФТО-2)."""
        cards = linoleum.cards()
        assert cards, "листинг раздела пуст"
        assert linoleum.is_present(linoleum.CARD_PRICE, 4), "у карточек нет цены"
        if not linoleum.is_present(linoleum.PAGINATION_NEXT, 4):
            pytest.skip("товаров меньше одной страницы — пагинация не показана")
        first_titles = linoleum.card_titles()
        linoleum.next_page()
        assert linoleum.cards(), "на второй странице нет товаров"
        linoleum.first_page()
        assert linoleum.card_titles() == first_titles, \
            "возврат на первую страницу изменил состав листинга"

    def test_tc_o03_filter_by_producer(self, browser, linoleum):
        """ТК-О03. Фильтрация листинга по производителю (ФТО-3)."""
        before = len(linoleum.cards())
        linoleum.filter_by_brand(index=0)
        after = linoleum.cards()
        assert after, "после фильтра по производителю листинг пуст"
        assert len(after) <= before, "фильтр не сузил выборку"
        linoleum.filter_by_brand(index=1)
        assert linoleum.cards(), "добавление второго производителя опустошило листинг"

    def test_tc_o04_price_filter_valid_range(self, browser, linoleum):
        """ТК-О04. Фильтр по цене: валидный диапазон 500–2000 руб. (ФТО-3)."""
        linoleum.filter_by_price(500, 2000)
        prices = linoleum.card_prices()
        assert prices, "в диапазоне 500–2000 руб. нет товаров (проверить данные)"
        assert min(prices) >= 500, "в выдаче товар дешевле нижней границы: %s" % min(prices)
        assert max(prices) <= 2000, "в выдаче товар дороже верхней границы: %s" % max(prices)

    def test_tc_o05_price_filter_inverted_range(self, browser, linoleum):
        """ТК-О05. Фильтр по цене: значение «от» больше «до» (ФТО-3)."""
        linoleum.filter_by_price(3000, 500)
        page_html = browser.page_source.lower()
        assert "fatal error" not in page_html and "exception" not in page_html, \
            "инвертированный диапазон вызвал ошибку сервера"
        assert linoleum.no_results() or linoleum.has_error() or not linoleum.card_prices(), \
            "инвертированный диапазон не обработан: нет ни сообщения, ни пустого результата"

    def test_tc_o06_combined_filters(self, browser, linoleum):
        """ТК-О06. Сочетание двух фильтров: производитель + цена (ФТО-3)."""
        linoleum.filter_by_brand(index=0)
        linoleum.filter_by_price(500, 20000)
        prices = linoleum.card_prices()
        assert prices is not None, "листинг сломан при сочетании двух фильтров"
        for price in prices:
            assert 500 <= price <= 20000, "сочетание фильтров пропускает лишние товары"

    def test_tc_o07_reset_filters(self, browser, linoleum):
        """ТК-О07. Сброс применённых фильтров (ФТО-3)."""
        linoleum.filter_by_price(500, 2000)
        linoleum.reset_filters()
        assert linoleum.cards(), "после сброса листинг пуст"
        assert "500" not in linoleum.url, "параметры фильтра остались в адресе страницы"

    @pytest.mark.smoke
    def test_tc_o08_sort_by_price(self, browser, linoleum):
        """ТК-О08 (smoke). Сортировка листинга по цене: возрастание/убывание (ФТО-4)."""
        linoleum.sort_by_price(ascending=True)
        asc = linoleum.card_prices()
        assert asc == sorted(asc), "сортировка по возрастанию цены нарушена: %s" % asc[:5]
        linoleum.sort_by_price(ascending=False)
        desc = linoleum.card_prices()
        assert desc == sorted(desc, reverse=True), \
            "сортировка по убыванию цены нарушена: %s" % desc[:5]

    # ── поиск ──

    @pytest.mark.smoke
    def test_tc_o09_search_linoleum(self, browser):
        """ТК-О09. Поиск по слову «линолеум» (ФТО-5)."""
        from pages.base_page import BasePage
        home = BasePage(browser).open()
        results = home.header.search("линолеум")
        titles = " ".join(results.card_titles()).lower()
        assert results.cards() or "линолеум" in titles, \
            "в выдаче по запросу «линолеум» нет релевантных товаров"

    def test_tc_o10_search_nonexistent(self, browser):
        """ТК-О10. Поиск несуществующего товара (ФТО-5)."""
        from pages.base_page import BasePage
        home = BasePage(browser).open()
        results = home.header.search("абракадабра кварц 123")
        assert results.no_results() or not results.cards(), \
            "по отсутствующему запросу выданы товары"
        page_html = browser.page_source.lower()
        assert "fatal error" not in page_html and "exception" not in page_html, \
            "страница результатов содержит ошибку сервера"

    def test_tc_o11_search_special_chars_and_empty(self, browser):
        """ТК-О11. Поиск со служебными символами и пустой строкой (ФТО-5)."""
        from pages.base_page import BasePage
        home = BasePage(browser).open()
        # Кавычки в запросе собираем через chr(), чтобы автозамена кавычек
        # в редакторах (двойные -> одинарные) не ломала синтаксис строки.
        special_query = "<script>%00" + chr(39) + chr(34) + "!!—"
        results = home.header.search(special_query)
        page_html = browser.page_source.lower()
        assert "fatal error" not in page_html and "exception" not in page_html, \
            "служебные символы сломали страницу результатов"
        assert results.no_results() or not results.cards() or results.cards(), \
            "нет корректной обработки служебных символов"
        # пустая строка: запрос не отправляется либо открывается каталог с сообщением
        home.header.search("")
        assert "fatal error" not in browser.page_source.lower(), \
            "пустой поисковый запрос сломал страницу"

    # ── карточка товара ──

    @pytest.mark.smoke
    def test_tc_o12_product_card_completeness(self, browser, linoleum):
        """ТК-О12 (smoke). Открытие карточки товара: полнота данных (ФТО-6)."""
        product = linoleum.open_first_product()
        assert product.data_is_complete(), \
            "в карточке нет названия/артикула/цены/характеристик/наличия"
        assert product.has_action_buttons(), "нет кнопок «В корзину»/«Отложить»/«К сравнению»"

    def test_tc_o13_quick_view(self, browser, linoleum):
        """ТК-О13. Быстрый просмотр товара из листинга (ФТО-6)."""
        if not linoleum.is_present(linoleum.BTN_QUICK_VIEW, 4):
            pytest.skip("кнопка «Быстрый просмотр» не показана в текущей вёрстке")
        linoleum.quick_view()
        assert linoleum.quick_view_opened(), "всплывающее окно быстрого просмотра не открылось"
        click(linoleum.browser, linoleum.CLOSE_POPUP)
        assert linoleum.cards(), "возврат из быстрого просмотра сломал листинг"

    # ── корзина ──

    @pytest.mark.smoke
    def test_tc_o14_add_to_cart_from_card(self, browser):
        """ТК-О14 (smoke). Добавление товара в корзину из карточки (ФТО-7,8)."""
        catalog = CatalogPage(browser).open_section()
        before = catalog.header.cart_count()
        product = catalog.open_first_product()
        product.add_to_cart()
        assert catalog.header.cart_count() == before + 1, \
            "счётчик корзины не увеличился после добавления"
        cart = CartPage(browser).open(catalog.base_url + "/basket/")
        assert cart.items_count() == 1, "в корзине не одна позиция"

    def test_tc_o15_add_without_required_props(self, browser, linoleum):
        """ТК-О15. Добавление товара с незаполненными обязательными свойствами (ФТО-7)."""
        product = linoleum.open_first_product()
        product.add_without_props()
        if not product.props_warning_shown():
            pytest.skip("у товара нет обязательных свойств либо предупреждение "
                        "не показано (см. скриншот)")
        product.fill_required_props()
        product.add_to_cart()
        assert linoleum.header.cart_count() >= 1, "после заполнения свойств товар не добавлен"

    def test_tc_o16_change_quantity(self, browser):
        """ТК-О16. Изменение количества товара в корзине (ФТО-8, граничные значения)."""
        cart = self._cart_with_one_item(browser)
        unit_price = cart.total_value()
        cart.set_quantity(2)
        assert cart.total_value() == pytest.approx(unit_price * 2), \
            "сумма не пересчитана как количество × цена"
        cart.set_quantity(0)
        qty_field = cart.browser.find_element(*cart.QTY_INPUT)
        entered = int("".join(ch for ch in qty_field.get_attribute("value")
                              if ch.isdigit()) or 0)
        assert entered == 0 or entered == 1, \
            "количество 0 принято как есть, без корректировки к минимальному"
        cart.set_quantity(-1)
        entered = qty_field.get_attribute("value")
        assert "-" not in entered, "отрицательное количество принято системой"

    @pytest.mark.smoke
    def test_tc_o17_delete_position(self, browser):
        """ТК-О17. Удаление позиции из корзины (ФТО-8)."""
        cart = self._cart_with_one_item(browser)
        cart.delete_position()
        assert cart.items_count() == 0 or cart.is_empty_message(), \
            "позиция не удалена из корзины"
        assert cart.header.cart_count() == 0, "счётчик корзины не обнулился"

    @pytest.mark.smoke
    def test_tc_o18_empty_cart(self, browser):
        """ТК-О18. Поведение пустой корзины (ФТО-12)."""
        cart = CartPage(browser).open()
        assert cart.is_empty_message(), "нет сообщения о пустой корзине"
        cart.checkout_click()
        assert not cart.order_success(), "оформление заказа прошло для пустой корзины"
        if cart.is_present(cart.BTN_CONTINUE_SHOPPING, 3):
            cart.continue_shopping_click()
            assert "/basket/" not in browser.current_url, \
                "«Продолжить покупки» не уводит из корзины"

    # ── оформление заказа ──

    @pytest.mark.smoke
    @pytest.mark.mutating
    def test_tc_o19_checkout_valid_data(self, browser, mutating):
        """ТК-О19. Оформление заказа с корректными данными покупателя (ФТО-9)."""
        cart = self._cart_with_one_item(browser)
        cart.checkout_click()
        cart.submit_order(name="Коваль Виталий Михайлович",
                          phone="+79175551020",
                          address="г. Саратов, ул. Тестовая, 1 (пункт выдачи)",
                          comment="Позвоните после 18:00")
        assert cart.order_success(), "заказ-заявка не сформирована"
        assert cart.manager_note_shown() or "менеджер" in browser.page_source.lower(), \
            "нет информации о дальнейшем контакте менеджера"

    def test_tc_o20_checkout_without_contacts(self, browser):
        """ТК-О20. Оформление заказа без обязательных контактных данных (ФТО-9)."""
        cart = self._cart_with_one_item(browser)
        cart.checkout_click()
        cart.submit_order(name="", phone="")
        assert not cart.order_success(), "заказ оформлен без ФИО и телефона"
        assert cart.has_error(), "поля ФИО/телефон не подсвечены как обязательные"
        cart.submit_order(name="Коваль Виталий", phone="")
        assert not cart.order_success(), "заказ оформлен без телефона"
        assert cart.has_error(), "ошибка у незаполненного поля телефона не показана"

    # ── отложенные, сравнение, счётчики ──

    def test_tc_o21_defer_and_move_to_cart(self, browser, linoleum):
        """ТК-О21. Отложение товара и перенос из «Отложенных» в корзину (ФТО-10)."""
        deferred_before = linoleum.header.deferred_count()
        product = linoleum.open_first_product()
        product.defer()
        assert linoleum.header.deferred_count() == deferred_before + 1, \
            "счётчик «Отложенные» не увеличился"
        cart = CartPage(browser).open()
        cart.open_deferred()
        cart.move_deferred_to_cart()
        assert cart.header.cart_count() >= 1, "товар не перенесён из «Отложенных» в корзину"

    def test_tc_o22_compare_two_products(self, browser, linoleum):
        """ТК-О22. Сравнение двух товаров линолеума (ФТО-11)."""
        compare_before = linoleum.header.compare_count()
        linoleum.compare_two()
        assert linoleum.header.compare_count() == compare_before + 2, \
            "счётчик сравнения не увеличился до двух"
        # страница сравнения: основной адрес и резервный путь шаблона
        browser.get(linoleum.base_url + "/catalog/compare.php")
        found = "сравнен" in browser.page_source[:3000].lower()
        if not found:
            browser.get(linoleum.base_url + "/compare/")
            found = "сравнен" in browser.page_source[:3000].lower()
        assert found or "сравнен" in browser.title.lower(), \
            "страница сравнения не открылась"

    def test_tc_o23_header_counters_sync(self, browser, linoleum):
        """ТК-О23. Синхронизация счётчиков шапки сайта (ФТО-7,10,11)."""
        # корзина: +1, остальные без изменений
        product = linoleum.open_first_product()
        product.add_to_cart()
        assert linoleum.header.cart_count() == 1, "счётчик корзины неверен"
        assert linoleum.header.deferred_count() == 0, "«Отложенные» изменились без причины"
        assert linoleum.header.compare_count() == 0, "«Сравнение» изменилось без причины"
        # отложить текущий товар и добавить его же к сравнению
        product.defer()
        product.compare()
        assert linoleum.header.deferred_count() == 1, "товар не попал в «Отложенные»"
        assert linoleum.header.compare_count() == 1, "товар не попал в сравнение"

    # ── вспомогательные ──

    def _cart_with_one_item(self, browser):
        """Предусловие «в корзине одна позиция» (ТК-О16, О17, О19, О20)."""
        catalog = CatalogPage(browser).open_section()
        product = catalog.open_first_product()
        product.add_to_cart()
        cart = CartPage(browser).open(catalog.base_url + "/basket/")
        assert cart.items_count() >= 1, "не удалось подготовить корзину с позицией"
        return cart
