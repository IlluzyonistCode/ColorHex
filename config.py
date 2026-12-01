# -*- coding: utf-8 -*-
"""Центральная конфигурация автотестов сайта color16.ru.

Все значения можно переопределить переменными окружения, не трогая код:
    COLOR16_BASE_URL, COLOR16_LOGIN_EMAIL, COLOR16_LOGIN_PASSWORD,
    COLOR16_SMS_CODE, COLOR16_HEADLESS, COLOR16_WAIT, COLOR16_RUN_MUTATING.
"""
import os

BASE_URL = os.getenv("COLOR16_BASE_URL", "https://color16.ru")

# Ключевые адреса сайта (объект тестирования — раздел каталога «Линолеум»)
LINOLEUM_URL = BASE_URL + "/catalog/napolnye_pokrytiya/linoleum/"
CART_URL = BASE_URL + "/basket/"
AUTH_URL = BASE_URL + "/auth/"
COMPARE_URL = BASE_URL + "/catalog/compare.php"

# Учётная запись для позитивных сценариев входа (данные из отчёта, ТК-А02)
LOGIN_EMAIL = os.getenv("COLOR16_LOGIN_EMAIL", "test.buyer@example.com")
LOGIN_PASSWORD = os.getenv("COLOR16_LOGIN_PASSWORD", "Linol_2026_test")
LOGIN_PHONE = os.getenv("COLOR16_LOGIN_PHONE", "+79091234567")

# Эталонный код подтверждения из SMS — выдаётся только в тестовой среде.
# Без него сценарии ТК-А01, ТК-А07, ТК-А08 переводятся в пропуск (skip).
SMS_CODE = os.getenv("COLOR16_SMS_CODE", "")

# Порог блокировки входа после неудачных попыток (требование ФТА-10, ТК-А11)
MAX_FAILED_ATTEMPTS = int(os.getenv("COLOR16_MAX_ATTEMPTS", "5"))

# Явные ожидания Selenium, сек
EXPLICIT_WAIT = int(os.getenv("COLOR16_WAIT", "15"))

# Безоконный режим браузера: 1 — headless (по умолчанию), 0 — с окном
HEADLESS = os.getenv("COLOR16_HEADLESS", "1") != "0"

# Предохранитель для сценариев, изменяющих данные сайта
# (регистрация ТК-Р01, блокировка учётки ТК-А11, оформление заказа ТК-О19):
# COLOR16_RUN_MUTATING=0 — такие тесты помечаются skip.
RUN_MUTATING = os.getenv("COLOR16_RUN_MUTATING", "1") == "1"
