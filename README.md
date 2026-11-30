# Pizzeria — Автотесты сайта пиццерии

Проект по автоматизации тестирования интернет-магазина пиццерии **Pizzeria**.

---

## 1. Описание проекта

Цель проекта — покрыть автотестами ключевые пользовательские сценарии сайта:
- основной флоу клиента (выбор пиццы -> корзина -> регистрация -> заказ);
- работу с промокодами;
- бонусную систему.

Автотесты написаны на **Python** с использованием **PyTest** и **Selenium**. Отчётность — **Allure Report**, логирование — модуль `logging`, стиль — **flake8**.

---

## 2. Стек технологий

| Инструмент | Назначение |
|---|---|
| Python 3.x | Язык написания тестов |
| PyTest | Фреймворк для запуска тестов |
| Selenium WebDriver | Автоматизация браузера |
| Allure Report | Визуализация результатов |
| flake8 | Линтер |
| logging | Логирование действий |

---

## 3. Структура проекта

```text
pizzeria-tests/
├── actions/                      # PageObject-модели и действия
│   ├── __init__.py
│   ├── account_actions.py        # Действия в аккаунте / регистрация
│   ├── bonus_actions.py          # Бонусная программа
│   ├── cart_actions.py           # Корзина
│   ├── checkout_actions.py       # Оформление заказа
│   ├── main_page_actions.py      # Главная страница и слайдер
│   ├── menu_actions.py           # Меню и десерты
│   └── product_actions.py        # Детали пиццы
├── fixtures/                     # Фикстуры PyTest
│   ├── __init__.py
│   └── browser.py                # Настройка драйвера
├── tests/                        # Тесты
│   ├── __init__.py
│   ├── test_account_registration.py
│   ├── test_bonus_program.py
│   ├── test_main_page.py
│   ├── test_menu_and_desserts.py
│   ├── test_order_placing.py
│   ├── test_pizza_details_page.py
│   ├── test_promo_bonus.py
│   └── test_shopping_cart.py
├── utils/
│   ├── __init__.py
│   └── helpers.py                # Вспомогательные функции
├── __init__.py
├── conftest.py                   # Глобальные фикстуры
├── environment.yml               # Окружение conda
├── pytest.ini                    # Конфигурация PyTest
├── setup.cfg                     # Конфигурация линтера (flake8)
└── README.md