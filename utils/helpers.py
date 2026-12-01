# -*- coding: utf-8 -*-
"""Вспомогательные функции автотестов color16.ru."""
import random
import re
import string


def unique_email(prefix="autotest"):
    """Уникальный e-mail, чтобы повторные прогоны не упирались в занятый адрес."""
    tail = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return "%s.%s@example.com" % (prefix, tail)


def random_digits(n):
    return "".join(random.choices(string.digits, k=n))


def random_mobile_phone():
    """Валидный российский мобильный номер строкой из 11 цифр, начинается с 9."""
    return "9" + random_digits(10)


def random_name():
    return "Тест " + "".join(random.choices(string.ascii_uppercase, k=5))


def price_to_number(text):
    """'2 350 руб.' -> 2350.0; если числа нет, возвращает None."""
    digits = re.sub(r"[^\d]", "", text.split("руб")[0])
    return float(digits) if digits else None
