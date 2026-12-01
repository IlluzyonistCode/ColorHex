# -*- coding: utf-8 -*-
"""Страница «Авторизация» /auth/: вход по телефону и паролю, режим регистрации.

Формы реализованы виджетом входа по номеру телефона (bxmaker-authuserphone-enter)
поверх стандартных форм Битрикса, поэтому локаторы собраны из нескольких
вариантов: подписи кнопок и полей, типовые имена input (USER_LOGIN,
USER_PASSWORD, PHONE, CODE) и классы виджета.
"""
import pytest
from selenium.webdriver.common.by import By

import config
from pages.base_page import BasePage, click, fill, is_present, wait_visible, error_texts


class AuthPage(BasePage):
    path = "/auth/"

    # ── переключение способов входа ──
    TAB_PHONE = (By.XPATH,
                 '//*[self::a or self::span or self::label or self::div][contains('
                 'normalize-space(.), "Телефон") or contains('
                 'normalize-space(.), "телефон")][1]')
    TAB_PASSWORD = (By.XPATH,
                    '//*[self::a or self::span or self::label][contains('
                    'normalize-space(.), "парол") or contains('
                    'normalize-space(.), "Парол")][1]')
    PHONE_INPUT = (By.CSS_SELECTOR,
                   'input[type="tel"], input[name="PHONE"], input[name="phone"], '
                   'input[name*="phone" i], input[placeholder*="телефон" i], '
                   '.bxmaker-authuserphone-enter input[type="text"]')
    BTN_NEXT = (By.XPATH,
                '//button[contains(normalize-space(.), "Далее") or '
                'contains(normalize-space(.), "Получить код") or '
                'contains(normalize-space(.), "Отправить код") or '
                'contains(normalize-space(.), "Продолжить")]|'
                '//input[contains(@value, "Далее") or contains(@value, "Получить код") or '
                'contains(@value, "Продолжить")]')
    SMS_OPTION = (By.XPATH,
                  '//*[self::label or self::span or self::div or self::li][contains('
                  'normalize-space(.), "SMS") or contains(normalize-space(.), "смс")][1]')
    CODE_INPUT = (By.CSS_SELECTOR,
                  'input[name="CODE"], input[name*="code" i], input[name*="otp" i], '
                  'input[placeholder*="код" i], input[autocomplete="one-time-code"]')
    BTN_DONE = (By.XPATH,
                '//button[contains(normalize-space(.), "Готово") or '
                'contains(normalize-space(.), "Подтвердить") or '
                'contains(normalize-space(.), "Войти")]|'
                '//input[contains(@value, "Готово") or contains(@value, "Подтвердить")]')
    BTN_RESEND = (By.XPATH,
                  '//*[self::button or self::a or self::span][contains('
                  'normalize-space(.), "Получить новый код") or contains('
                  'normalize-space(.), "Отправить код") or contains('
                  'normalize-space(.), "Отправить повторно")][1]')
    TIMER_TEXT = (By.XPATH,
                  '//*[contains(text(), "сек") or contains(text(), "Повтор") or '
                  'contains(text(), "повтор")]')

    # ── вход по паролю ──
    EMAIL_INPUT = (By.CSS_SELECTOR,
                   'input[name="USER_LOGIN"], input[name*="login" i], '
                   'input[type="email"], input[autocomplete="username"]')
    PASSWORD_INPUT = (By.CSS_SELECTOR,
                      'input[name="USER_PASSWORD"], input[type="password"]')
    BTN_SUBMIT = (By.XPATH,
                  '//button[contains(normalize-space(.), "Войти") or '
                  'contains(normalize-space(.), "Авторизоват")]|'
                  '//input[contains(@value, "Войти") or contains(@value, "Авторизоват")]')
    FORGOT_LINK = (By.XPATH,
                   '//a[contains(normalize-space(.), "Не помню пароль") or '
                   'contains(normalize-space(.), "Забыли пароль") or '
                   'contains(normalize-space(.), "Восстановить")]')
    RESTORE_EMAIL = (By.CSS_SELECTOR,
                     'input[type="email"], input[name="USER_LOGIN"], '
                     'input[name*="phone" i], input[type="tel"]')
    RESTORE_SUBMIT = (By.XPATH,
                      '//button[contains(normalize-space(.), "Отправить")]|'
                      '//input[contains(@value, "Отправить")]')
    RESTORE_MESSAGE = (By.XPATH,
                       '//*[contains(normalize-space(.), "инструкц") or '
                       'contains(normalize-space(.), "письмо") or '
                       'contains(normalize-space(.), "отправлен")][1]')

    # ── согласие на обработку ПД ──
    CONSENT_YES = (By.XPATH,
                   '//*[self::label or self::span or self::a][contains('
                   'normalize-space(.), "Принимаю") or contains('
                   'normalize-space(.), "Согласен") or contains('
                   'normalize-space(.), "согласие")][1]')
    CONSENT_NO = (By.XPATH,
                  '//*[self::label or self::span or self::a][contains('
                  'normalize-space(.), "Не принимаю") or contains('
                  'normalize-space(.), "не согласен")][1]')

    # ── режим регистрации ──
    REG_TAB = (By.XPATH,
               '//a[contains(normalize-space(.), "Регистрац")]|'
               '//button[contains(normalize-space(.), "Регистрац")]|'
               '//*[self::span or self::div][contains('
               'normalize-space(.), "Зарегистрироваться")][1]')
    REG_LAST_NAME = (By.CSS_SELECTOR,
                     'input[name="USER_LAST_NAME"], input[name*="last_name" i], '
                     'input[placeholder*="Фамили" i], input[name*="SURNAME" i]')
    REG_NAME = (By.CSS_SELECTOR,
                'input[name="USER_NAME"], input[name="NAME"], '
                'input[name*="first_name" i], input[placeholder*="Имя" i]')
    REG_PHONE = (By.CSS_SELECTOR,
                 'input[type="tel"], input[name*="PHONE" i], '
                 'input[placeholder*="телефон" i]')
    REG_EMAIL = (By.CSS_SELECTOR,
                 'input[name="USER_EMAIL"], input[type="email"], '
                 'input[name*="email" i], input[autocomplete="email"]')
    REG_BIRTHDATE = (By.CSS_SELECTOR,
                     'input[name*="BIRTH" i], input[name*="birthday" i], '
                     'input[placeholder*="д.р." i], input[placeholder*="Дата рождения" i]')
    REG_LOGIN = (By.CSS_SELECTOR,
                 'input[name="USER_LOGIN"], input[name*="login" i]')
    REG_PASSWORD = (By.CSS_SELECTOR,
                    'input[name="USER_PASSWORD"], input[type="password"]')
    REG_CONFIRM = (By.CSS_SELECTOR,
                   'input[name="USER_CONFIRM_PASSWORD"], '
                   'input[name*="confirm" i][type="password"]')
    REG_CAPTCHA = (By.CSS_SELECTOR,
                   'iframe[src*="recaptcha"], div.g-recaptcha, iframe[title*="робот" i], '
                   'div[data-sitekey], iframe[src*="captcha"], img[src*="captcha"]')
    REG_PD_CHECKBOX = (By.CSS_SELECTOR,
                       'input[type="checkbox"][name*="CONFIRM"], '
                       'input[type="checkbox"][name*="DATA"], '
                       'input[type="checkbox"][name*="consent" i], '
                       'input[type="checkbox"][name*="AGREE" i]')
    REG_SUBMIT = (By.XPATH,
                  '//button[contains(normalize-space(.), "Продолжить") or '
                  'contains(normalize-space(.), "Зарегистрировать") or '
                  'contains(normalize-space(.), "Отправить")]|'
                  '//input[contains(@value, "Продолжить") or '
                  'contains(@value, "Зарегистрировать") or contains(@value, "Отправить")]')
    REQUIRED_FIELDS = (By.CSS_SELECTOR,
                       '.form-error, .invalid-feedback, .has-error, '
                       '[class*="error"], [class*="alert"]')

    # ── результаты ──
    ERROR_AREA = (By.CSS_SELECTOR,
                  '.form-error, .alert-danger, .invalid-feedback, '
                  '[class*="error"], [class*="alert-danger"], [class*="alert-warning"]')
    GENERIC_LOGIN_ERROR = (By.XPATH,
                           '//*[contains(normalize-space(.), "Неверный логин") or '
                           'contains(normalize-space(.), "неверно введен") or '
                           'contains(normalize-space(.), "ошибк")][1]')

    # ── служебные методы ──

    def enter_password_mode(self):
        if is_present(self.browser, self.TAB_PASSWORD, 3):
            click(self.browser, self.TAB_PASSWORD)
        return self

    def enter_phone_mode(self):
        if is_present(self.browser, self.TAB_PHONE, 3):
            click(self.browser, self.TAB_PHONE)
        return self

    def login_by_password(self, email, password):
        """Сценарий входа по e-mail и паролю (ТК-А02–ТК-А04, ТК-А11)."""
        self.enter_password_mode()
        fill(self.browser, self.EMAIL_INPUT, email)
        fill(self.browser, self.PASSWORD_INPUT, password)
        self._accept_consent_if_presented()
        click(self.browser, self.BTN_SUBMIT)
        return self

    def login_by_phone(self, phone, sms_code):
        """Вход по номеру телефона с кодом из SMS (ТК-А01, ТК-А06, ТК-А07)."""
        self.enter_phone_mode()
        fill(self.browser, self.PHONE_INPUT, phone)
        click(self.browser, self.BTN_NEXT)
        if is_present(self.browser, self.SMS_OPTION, 5):
            click(self.browser, self.SMS_OPTION)
        wait_visible(self.browser, self.CODE_INPUT)
        fill(self.browser, self.CODE_INPUT, sms_code)
        click(self.browser, self.BTN_DONE)
        return self

    def request_sms(self, phone):
        """Только запросить код подтверждения (ТК-А06, ТК-А08)."""
        self.enter_phone_mode()
        fill(self.browser, self.PHONE_INPUT, phone)
        click(self.browser, self.BTN_NEXT)
        if is_present(self.browser, self.SMS_OPTION, 5):
            click(self.browser, self.SMS_OPTION)
        wait_visible(self.browser, self.CODE_INPUT)
        return self

    def _accept_consent_if_presented(self):
        """Согласие на обработку ПД: если виджет показан — принимаем (ФТА-8)."""
        if is_present(self.browser, self.CONSENT_YES, 3):
            click(self.browser, self.CONSENT_YES)

    def decline_consent(self):
        click(self.browser, self.CONSENT_NO)
        click(self.browser, self.BTN_SUBMIT)
        return self

    def open_registration(self):
        if is_present(self.browser, self.REG_TAB, 4):
            click(self.browser, self.REG_TAB)
        return self

    def captcha_gate(self, timeout=4):
        """reCAPTCHA на форме: автоматический прогон невозможен — skip.

        Капча не решается автоматом принципиально (и требование ФТР-7 этого
        не предполагает), поэтому сценарий выполняется вручную либо в
        тестовой среде без капчи.
        """
        if self.is_present(self.REG_CAPTCHA, timeout):
            pytest.skip("форма защищена reCAPTCHA — сценарий выполняется вручную "
                        "или на тестовой среде без капчи")

    def register(self, last_name, first_name, phone, email, password,
                 birthdate=None, login=None, with_pd=True, with_captcha=False):
        """Заполнение формы регистрации и отправка (ТК-Р01–ТК-Р12)."""
        self.open_registration()
        fill(self.browser, self.REG_LAST_NAME, last_name)
        fill(self.browser, self.REG_NAME, first_name)
        fill(self.browser, self.REG_PHONE, phone)
        fill(self.browser, self.REG_EMAIL, email)
        if birthdate and is_present(self.browser, self.REG_BIRTHDATE, 2):
            fill(self.browser, self.REG_BIRTHDATE, birthdate)
        if login and is_present(self.browser, self.REG_LOGIN, 2):
            fill(self.browser, self.REG_LOGIN, login)
        fill(self.browser, self.REG_PASSWORD, password)
        if is_present(self.browser, self.REG_CONFIRM, 2):
            fill(self.browser, self.REG_CONFIRM, password)
        if with_pd:
            for box in self.browser.find_elements(*self.REG_PD_CHECKBOX):
                if not box.is_selected():
                    box.click()
        if with_captcha and is_present(self.browser, self.REG_CAPTCHA, 2):
            pytest.skip("reCAPTCHA требует ручного прохождения — "
                        "сценарий выполняется вручную или в тестовой среде")
        click(self.browser, self.REG_SUBMIT)
        return self

    def errors(self):
        return error_texts(self.browser)

    def has_error(self):
        return is_present(self.browser, self.ERROR_AREA, 4)

    def restore_password(self, email):
        """Восстановление доступа (ТК-А09)."""
        click(self.browser, self.FORGOT_LINK)
        fill(self.browser, self.RESTORE_EMAIL, email)
        click(self.browser, self.RESTORE_SUBMIT)
        return self

    def logged_in(self):
        """Признак авторизации: «Мой/Личный кабинет» или «Выйти» в шапке (ФТА-9)."""
        return self.is_present(HeaderCabinet(), 6)

    def no_login_error(self):
        """True, если на странице нет сообщений об ошибке входа."""
        return not self.has_error()


def HeaderCabinet():
    from pages.base_page import Header
    return Header.LINK_CABINET
