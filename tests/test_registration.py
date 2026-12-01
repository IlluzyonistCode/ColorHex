# -*- coding: utf-8 -*-
"""Тест-кейсы формы регистрации ТК-Р01–ТК-Р12 (раздел 7.3 отчёта).

Требования ФТР-1 … ФТР-10; smoke-набор не включает регистрацию на рабочем
сайте; regression: все 12.
"""
import pytest

import config
from pages.auth_page import AuthPage
from utils.helpers import unique_email, random_mobile_phone, random_name


def valid_form_data():
    """Корректные значения полей (по образцу ТК-Р01 отчёта)."""
    return dict(
        last_name="Коваль",
        first_name="Виталий",
        phone=random_mobile_phone(),
        email=unique_email("new.buyer"),
        password="Linoleum26",
    )


@pytest.mark.registration
@pytest.mark.regression
class TestRegistration:
    """Регистрация покупателя: валидация полей и бизнес-правила."""

    @pytest.mark.smoke
    @pytest.mark.mutating
    def test_tc_r01_successful_registration(self, browser, mutating):
        """ТК-Р01. Успешная регистрация нового покупателя (ФТР-1,8,9)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        page.register(with_pd=True, **data)
        assert page.logged_in(), "после успешной регистрации нет автоматической авторизации"
        assert page.is_present(page.header.BTN_LOGOUT, 5), "нет «Мой кабинет»/«Выйти» в шапке"

    def test_tc_r02_empty_required_fields(self, browser):
        """ТК-Р02. Отправка формы с пустыми обязательными полями (ФТР-1,10)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        page.open_registration()
        page.register(last_name="", first_name="", phone="", email="",
                      password="", with_pd=True)
        errors = page.errors()
        assert errors, "обязательные пустые поля не подсвечены сообщениями"

        # частичное заполнение: ошибки только у оставшихся полей
        page.register(last_name="Коваль", first_name="Виталий", phone="",
                      email="", password="", with_pd=True)
        remaining = page.errors()
        assert remaining, "после частичного заполнения нет ошибок у незаполненных полей"

    def test_tc_r03_phone_invalid_format(self, browser):
        """ТК-Р03. Телефон в недопустимом формате при регистрации (ФТР-2)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()

        data.update(phone=random_mobile_phone()[:10])  # 10 цифр, без кода страны
        page.register(**data)
        assert page.has_error(), "10-значный номер принят без сообщения о формате"

        data.update(phone="+7 (917) 5XX-aa")  # буквы в номере
        page.register(**data)
        assert page.has_error(), "номер с буквами принят без ошибки валидации"

    def test_tc_r04_already_used_phone(self, browser, real_account):
        """ТК-Р04. Регистрация на уже занятый телефон (ФТР-2, см. ТК-А01).

        Нужна реально занятая учётка (COLOR16_LOGIN_PHONE) — без неё
        проверка «занятого» номера не имеет смысла.
        """
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        data.update(phone=config.LOGIN_PHONE.replace("+7", ""))  # занятый номер
        page.register(**data)
        assert page.has_error(), "нет сообщения о существующей учётной записи по телефону"

    def test_tc_r05_email_invalid_format(self, browser):
        """ТК-Р05. E-mail с недопустимым форматом (ФТР-3)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()

        for bad_email in ("new.buyer-example.com", "new.buyer@"):
            data.update(email=bad_email)
            page.register(**data)
            assert page.has_error(), "невалидный e-mail %s не отклонён" % bad_email

    def test_tc_r06_already_used_email(self, browser, real_account):
        """ТК-Р06. Регистрация на уже занятый e-mail (ФТР-3, см. ТК-А02).

        Нужна реально занятая учётка (COLOR16_LOGIN_EMAIL).
        """
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        data.update(email=config.LOGIN_EMAIL)  # занятый e-mail
        page.register(**data)
        assert page.has_error(), "нет сообщения о занятом e-mail"

    @pytest.mark.mutating
    def test_tc_r07_birthdate_format_and_future(self, browser, mutating):
        """ТК-Р07. Дата рождения: неверный формат и будущая дата (ФТР-4).

        Помечен mutating: последний шаг отправляет полностью валидную форму.
        """
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        if not page.is_present(page.REG_BIRTHDATE, 3):
            pytest.skip("поле даты рождения отсутствует на текущей форме")

        page.register(birthdate="29121990", **data)
        raw = browser.find_element(*page.REG_BIRTHDATE).get_attribute("value")
        assert page.has_error() or "." in raw, \
            "неверный формат даты не отклонён и не приведён маской к дд.мм.гггг"

        page.register(birthdate="01.12.2027", **data)
        assert page.has_error(), "будущая дата рождения не отклонена"

        page.register(birthdate="29.12.1990", **data)
        assert not page.has_error(), "валидная дата рождения отклонена ошибкой"

    @pytest.mark.mutating
    def test_tc_r08_password_boundaries(self, browser, mutating):
        """ТК-Р08. Пароль короче минимальной длины и граничной длины (ФТР-5).

        Помечен mutating: последний шаг (9 символов) отправляет валидную форму.
        """
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()

        data.update(password="Lin2026")          # 7 символов — ниже границы
        page.register(**data)
        assert page.has_error(), "пароль из 7 символов принят"

        data.update(password="12345678")         # 8 символов, только цифры
        page.register(**data)
        assert page.has_error(), "пароль только из цифр принят без замечаний"

        data.update(password="Linoleum26")       # 9 символов, буквы и цифры
        page.register(**data)
        assert not page.has_error(), "граничный валидный пароль отклонён"

    def test_tc_r09_busy_login(self, browser, real_account):
        """ТК-Р09. Регистрация с уже занятым логином (ФТР-6).

        Нужен реально занятый логин (из COLOR16_LOGIN_EMAIL).
        """
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        if not page.is_present(page.REG_LOGIN, 3):
            pytest.skip("поле «Логин» отсутствует: вход выполняется по e-mail/телефону")
        data.update(login="test.buyer")          # занятый логин
        page.register(**data)
        assert page.has_error(), "нет сообщения о занятом логине"

    @pytest.mark.mutating
    def test_tc_r10_without_captcha(self, browser, mutating):
        """ТК-Р10. Отправка формы без прохождения проверки «не робот» (ФТР-7)."""
        page = AuthPage(browser).open()
        if not page.is_present(page.REG_CAPTCHA, 4):
            pytest.skip("reCAPTCHA не показана (тестовая среда или отключена)")
        data = valid_form_data()
        page.register(with_pd=True, **data)      # captcha не пройдена
        assert page.has_error() or not page.logged_in(), \
            "регистрация прошла без проверки «не робот»"

    def test_tc_r11_without_pd_consent(self, browser):
        """ТК-Р11. Регистрация без согласия на обработку ПД (ФТР-8)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        page.register(with_pd=False, **data)
        assert page.has_error() or not page.logged_in(), \
            "регистрация выполнена без согласия на обработку ПД"

    def test_tc_r12_values_preserved_after_error(self, browser):
        """ТК-Р12. Сохранение введённых значений после ошибки валидации (ФТР-10)."""
        page = AuthPage(browser).open()
        page.captcha_gate()
        data = valid_form_data()
        data.update(email="new.buyer#example.com")           # некорректный e-mail
        page.register(with_pd=True, **data)
        assert page.has_error(), "ошибка валидации e-mail не показана"

        name_field = browser.find_element(*page.REG_NAME)
        assert name_field.get_attribute("value") == data["first_name"], \
            "значение поля «Имя» не сохранилось после ошибки валидации"
        surname_field = browser.find_element(*page.REG_LAST_NAME)
        assert surname_field.get_attribute("value") == data["last_name"], \
            "значение поля «Фамилия» не сохранилось после ошибки валидации"
        pwd_field = browser.find_element(*page.REG_PASSWORD)
        assert pwd_field.get_attribute("value") == data["password"], \
            "пароль не сохранился после ошибки валидации"
