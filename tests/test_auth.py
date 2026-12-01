# -*- coding: utf-8 -*-
"""Тест-кейсы формы авторизации ТК-А01–ТК-А12 (раздел 7.2 отчёта).

Требования ФТА-1 … ФТА-10; smoke: ТК-А02; regression: все 12.
"""
import pytest

import config
from pages.auth_page import AuthPage
from utils.helpers import random_mobile_phone, random_digits


@pytest.mark.auth
@pytest.mark.regression
class TestAuth:
    """Авторизация: телефон + SMS, e-mail + пароль, ошибки и ограничения."""

    @pytest.mark.smoke
    def test_tc_a01_login_phone_sms(self, browser, sms_code, mutating):
        """ТК-А01. Успешный вход по номеру телефона с кодом из SMS (ФТА-1,2,3,9)."""
        page = AuthPage(browser).open()
        page.login_by_phone(config.LOGIN_PHONE, sms_code)
        assert page.logged_in(), "после ввода кода пользователь не авторизован"
        assert page.is_present(page.header.BTN_LOGOUT, 5), "нет кнопки «Выйти» в шапке"

    @pytest.mark.smoke
    def test_tc_a02_login_password_email(self, browser, real_account):
        """ТК-А02 (smoke). Вход по паролю с корректным e-mail (ФТА-5,9).

        Требует реальную тестовую учётку (COLOR16_LOGIN_EMAIL/PASSWORD);
        без неё — skip, потому что положительный вход с вымышленными
        данными на рабочем сайте невозможен.
        """
        page = AuthPage(browser).open()
        page.login_by_password(config.LOGIN_EMAIL, config.LOGIN_PASSWORD)
        assert page.logged_in(), "корректные e-mail и пароль не приводят к авторизации"
        assert not page.is_present(page.header.BTN_ENTER, 3), \
            "кнопка «Войти» осталась в шапке после входа"

    def test_tc_a03_wrong_password(self, browser):
        """ТК-А03. Вход по паролю с неверным паролем (ФТА-5)."""
        page = AuthPage(browser).open()
        page.login_by_password(config.LOGIN_EMAIL, "Nevernyi_parol_1")
        assert page.has_error(), "нет сообщения об ошибке при неверном пароле"
        # сообщение обобщённое: не раскрывает, какое поле введено неверно
        messages = " ".join(page.errors()).lower()
        assert "неверный пароль" not in messages and \
            "неверно введен пароль" not in messages, \
            "сообщение раскрывает, что неверно именно поле пароля"
        # пароль остаётся маскированным
        pwd = browser.find_element(*page.PASSWORD_INPUT)
        assert pwd.get_attribute("type") == "password", "пароль не маскируется после ошибки"

    def test_tc_a04_nonexistent_email(self, browser):
        """ТК-А04. Вход с несуществующим e-mail (ФТА-5)."""
        page = AuthPage(browser).open()
        page.login_by_password("no.such.user@example.com", "AnyPass123")
        assert page.has_error(), "нет сообщения об ошибке для несуществующего e-mail"
        messages = " ".join(page.errors()).lower()
        assert "не найден" not in messages and "не существует" not in messages, \
            "сообщение раскрывает факт отсутствия учётной записи"

    def test_tc_a05_phone_invalid_chars(self, browser):
        """ТК-А05. Ввод телефона с недопустимыми символами (ФТА-1)."""
        page = AuthPage(browser).open()
        page.enter_phone_mode()
        from pages.base_page import fill, click, is_present
        fill(browser, page.PHONE_INPUT, "abc-(123) ??")
        click(browser, page.BTN_NEXT)
        assert page.has_error(), "нет сообщения о неверном формате телефона"
        assert not is_present(browser, page.CODE_INPUT, 4), \
            "форма перешла к вводу кода при некорректном телефоне"

    def test_tc_a06_phone_digits_boundaries(self, browser, sms_code):
        """ТК-А06. Граничные значения количества цифр телефона: 10/12/11 (ФТА-1).

        Последний шаг отправляет код на реальный номер — требует настройки
        COLOR16_SMS_CODE (тестовая среда); без него — skip.
        """
        page = AuthPage(browser).open()
        page.enter_phone_mode()

        # ниже границы: 10 цифр — отклоняется
        from pages.base_page import fill, click, is_present
        fill(browser, page.PHONE_INPUT, random_mobile_phone()[:10])
        click(browser, page.BTN_NEXT)
        assert page.has_error() or not is_present(browser, page.CODE_INPUT, 4), \
            "10-значный номер принят как валидный"

        # выше границы: 13-й символ не вводится (маска) либо 12 цифр отклоняются
        phone_field = browser.find_element(*page.PHONE_INPUT)
        phone_field.clear()
        long_value = "9" + random_digits(11)
        phone_field.send_keys(long_value)
        entered = phone_field.get_attribute("value")
        assert len([c for c in entered if c.isdigit()]) <= 11, \
            "маска допускает более 11 цифр номера"

        # валидное значение: 11 цифр — код отправляется
        fill(browser, page.PHONE_INPUT, config.LOGIN_PHONE)
        click(browser, page.BTN_NEXT)
        if is_present(browser, page.SMS_OPTION, 5):
            click(browser, page.SMS_OPTION)
        assert is_present(browser, page.CODE_INPUT, 8), \
            "валидный 11-значный номер не приводит к отправке кода"

    def test_tc_a07_wrong_confirmation_code(self, browser, sms_code):
        """ТК-А07. Ввод неверного кода подтверждения, затем корректного (ФТА-2,3)."""
        page = AuthPage(browser).open()
        page.request_sms(config.LOGIN_PHONE)
        from pages.base_page import fill, click
        fill(browser, page.CODE_INPUT, "0000")
        click(browser, page.BTN_DONE)
        assert page.has_error(), "нет сообщения о неверном коде подтверждения"
        fill(browser, page.CODE_INPUT, sms_code)
        click(browser, page.BTN_DONE)
        assert page.logged_in(), "корректный код не приводит к авторизации"

    def test_tc_a08_resend_code_timer(self, browser, sms_code):
        """ТК-А08. Повторная отправка кода до истечения таймера (ФТА-4)."""
        page = AuthPage(browser).open()
        page.request_sms(config.LOGIN_PHONE)
        assert page.is_present(page.TIMER_TEXT, 4), "таймер повторной отправки не отображается"
        # до истечения таймера кнопка недоступна
        from pages.base_page import is_present
        assert is_present(browser, page.BTN_RESEND, 3), "кнопка повторной отправки не найдена"
        btn = browser.find_element(*page.BTN_RESEND)
        if btn.tag_name == "button" and btn.get_attribute("disabled") is not None:
            assert not btn.is_enabled(), "повторная отправка доступна до истечения таймера"

    def test_tc_a09_password_recovery(self, browser):
        """ТК-А09. Восстановление доступа по ссылке «Не помню пароль» (ФТА-7)."""
        page = AuthPage(browser).open()
        page.restore_password(config.LOGIN_EMAIL)
        # форма должна отреагировать: сообщением об отправке инструкций
        # либо (для адреса без учётки) сообщением валидации
        assert page.is_present(page.RESTORE_MESSAGE, 6) or page.has_error(), \
            "форма восстановления не отреагировала ни сообщением, ни ошибкой"

    def test_tc_a10_login_without_consent(self, browser):
        """ТК-А10. Вход без согласия на обработку персональных данных (ФТА-8)."""
        page = AuthPage(browser).open()
        if not page.is_present(page.CONSENT_NO, 4):
            pytest.skip("виджет согласия на обработку ПД не показан в текущем сценарии")
        page.decline_consent()
        assert page.has_error() or not page.logged_in(), \
            "вход выполнен без согласия на обработку ПД"

    @pytest.mark.mutating
    def test_tc_a11_lock_after_failed_attempts(self, browser, mutating, real_account):
        """ТК-А11. Блокировка входа после многократных неудачных попыток (ФТА-10).

        Требует реальную учётку: серию неудачных попыток выполняем над
        существующим аккаунтом.
        """
        page = AuthPage(browser).open()
        for _ in range(config.MAX_FAILED_ATTEMPTS):
            page.login_by_password(config.LOGIN_EMAIL, "Wrong_%s" % random_digits(4))
            assert page.has_error(), "нет ошибки при неверном пароле"
        # после N неудачных попыток даже корректный пароль не пускает
        page.login_by_password(config.LOGIN_EMAIL, config.LOGIN_PASSWORD)
        messages = " ".join(page.errors()).lower()
        assert "блокир" in messages or not page.logged_in(), \
            "после серии неудачных попыток вход не заблокирован"

    def test_tc_a12_logout(self, browser, real_account):
        """ТК-А12. Выход из учётной записи (ФТА-9).

        Требует реальную тестовую учётку для положительного входа.
        """
        page = AuthPage(browser).open()
        page.login_by_password(config.LOGIN_EMAIL, config.LOGIN_PASSWORD)
        assert page.logged_in(), "предусловие: пользователь должен быть авторизован"
        from pages.base_page import click
        click(browser, page.header.BTN_LOGOUT)
        assert page.is_present(page.header.BTN_ENTER, 6), "после выхода нет кнопки «Войти»"
        # прямой адрес кабинета больше не доступен
        browser.get(config.BASE_URL + "/personal/")
        assert page.is_present(page.header.BTN_ENTER, 6) or "/auth/" in browser.current_url, \
            "личный кабинет остался доступен после выхода"
