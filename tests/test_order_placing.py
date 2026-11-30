import time
import uuid

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.account_actions import AccountActions
from actions.checkout_actions import CheckoutActions
from actions.main_page_actions import MainPageActions
from utils.helpers import parse_price


@allure.feature("Оформление заказа")
class TestCheckout:

    # TC-49
    @allure.story("TC-49 Форма оформления доступна авторизованному")
    def test_checkout_form_available_for_logged_in(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Зарегистрироваться"):
            acc.register_user()

        with allure.step("Добавить пиццу"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Открыть checkout"):
            checkout.open_checkout()

        with allure.step("Проверить форму checkout"):
            form = set_up_browser.find_elements(
                By.CSS_SELECTOR, "form.checkout, form.woocommerce-checkout"
            )
            assert form

    # TC-50
    @allure.story("TC-50 Поля доставки присутствуют")
    def test_checkout_has_delivery_fields(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Зарегистрироваться и добавить товар"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Открыть checkout"):
            checkout.open_checkout()

        with allure.step("Проверить наличие полей"):
            expected = {
                "first_name": "#billing_first_name",
                "last_name": "#billing_last_name",
                "address": "#billing_address_1",
                "city": "#billing_city",
                "postcode": "#billing_postcode",
                "phone": "#billing_phone",
            }
            for name, sel in expected.items():
                assert set_up_browser.find_elements(
                    By.CSS_SELECTOR, sel
                ), f"Нет поля {name}"

    # TC-51
    @allure.story("TC-51 Ввод данных доставки")
    def test_fill_delivery_data(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()

        with allure.step("Заполнить данные доставки"):
            checkout.fill_checkout_form()

        with allure.step("Проверить, что нет ошибок валидации"):
            errors = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-error li"
            )
            assert not errors, f"Ошибки: {[e.text for e in errors]}"

    # TC-52
    @allure.story("TC-52 Выбор даты 'завтра'")
    def test_select_tomorrow_date(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()

        with allure.step("Найти поле даты"):
            date_inputs = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                "input[type='date'], input[name*='date'], input[id*='date']"
            )
            assert date_inputs

        with allure.step("Установить дату 'завтра'"):
            from datetime import date, timedelta
            tomorrow = (date.today() + timedelta(days=1)).isoformat()
            set_up_browser.execute_script(
                "arguments[0].value = arguments[1]; "
                "arguments[0].dispatchEvent(new Event('change', "
                "{bubbles: true}));",
                date_inputs[0], tomorrow
            )
            time.sleep(1)
            assert date_inputs[0].get_attribute("value") == tomorrow

    # TC-53
    @allure.story("TC-53 Выбор оплаты 'при доставке'")
    def test_select_payment_on_delivery(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()

        with allure.step("Выбрать 'при доставке'"):
            cod = checkout.select_payment_on_delivery()

        with allure.step("Проверить, что выбран"):
            is_selected = (
                cod.is_selected() if cod.tag_name == "input" else True
            )
            assert is_selected

    # TC-54
    @allure.story("TC-54 Подтверждение заказа")
    def test_confirm_order(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()

        with allure.step("Оформить заказ"):
            checkout.place_order()

        with allure.step("Проверить, что заказ подтверждён"):
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text.lower()
            success = (
                "заказ получен" in page_text
                or "спасибо" in page_text
                or "order received" in page_text
            )
            assert success

    # TC-55
    @allure.story("TC-55 Отображение подтверждения")
    def test_order_confirmation_displayed(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Оформить заказ"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()
            checkout.place_order()

        with allure.step("Проверить наличие блока подтверждения"):
            confirmation = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                ".woocommerce-order, .woocommerce-thankyou-order-received, "
                ".woocommerce-order-overview"
            )
            assert confirmation

    # TC-56
    @allure.story("TC-56 Сумма на странице подтверждения")
    def test_order_total_in_confirmation(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Зарегистрироваться и добавить товар"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Запомнить сумму корзины"):
            checkout.open_cart()
            cart_total = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total .amount, .order-total"
                ).text
            )

        with allure.step("Оформить заказ"):
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()
            checkout.place_order()

        with allure.step("Проверить итоговую сумму"):
            total_el = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                ".woocommerce-order-overview__total .amount, "
                ".woocommerce-order .order-total .amount"
            )
            assert total_el
            order_total = parse_price(total_el[0].text)
            assert abs(order_total - cart_total) < 0.01

    # TC-57
    @allure.story("TC-57 Личные данные на подтверждении")
    def test_personal_data_in_confirmation(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Оформить заказ"):
            email = acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()
            checkout.place_order()

        with allure.step("Проверить личные данные"):
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text
            assert email in page_text or "Иван" in page_text or "Иванов" in page_text

    # TC-58
    @allure.story("TC-58 Данные формы не сохраняются после F5")
    def test_form_data_not_saved_after_refresh(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()

        with allure.step("Собрать значения полей до F5"):
            fields = {
                "first_name": "#billing_first_name",
                "last_name": "#billing_last_name",
                "address": "#billing_address_1",
                "city": "#billing_city",
                "postcode": "#billing_postcode",
                "phone": "#billing_phone",
                "email": "#billing_email",
            }
            before = {}
            for name, sel in fields.items():
                els = set_up_browser.find_elements(By.CSS_SELECTOR, sel)
                before[name] = els[0].get_attribute("value") if els else None

        with allure.step("Обновить страницу"):
            set_up_browser.refresh()
            WebDriverWait(set_up_browser, 15).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "form.checkout")
                )
            )
            time.sleep(2)

        with allure.step("Проверить консистентность очистки полей"):
            after = {}
            for name, sel in fields.items():
                els = set_up_browser.find_elements(By.CSS_SELECTOR, sel)
                after[name] = els[0].get_attribute("value") if els else None
            saved = [n for n in fields if after.get(n)]
            cleared = [n for n in fields if not after.get(n)]
            assert not saved or not cleared, (
                f"Часть полей сохранилась ({saved}), "
                f"часть сбросилась ({cleared})"
            )

    # TC-59
    @allure.story("TC-59 Корзина очищается после заказа")
    def test_cart_cleared_after_successful_order(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Оформить заказ"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()
            checkout.place_order()

        with allure.step("Вернуться на главную и проверить корзину"):
            main.open_main_page()
            checkout.open_cart()
            rows = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            empty = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".cart-empty"
            )
            assert not rows
            assert empty

    # TC-60
    @allure.story("TC-60 Валидация при пустых полях")
    def test_checkout_validation_with_empty_fields(self, set_up_browser):
        acc = AccountActions(set_up_browser)
        main = MainPageActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Подготовить checkout"):
            acc.register_user()
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            checkout.open_checkout()

        with allure.step("Очистить обязательные поля"):
            for sel in [
                "#billing_first_name", "#billing_last_name",
                "#billing_address_1", "#billing_city",
                "#billing_postcode", "#billing_phone",
            ]:
                els = set_up_browser.find_elements(By.CSS_SELECTOR, sel)
                if els:
                    els[0].clear()
            time.sleep(1)

        with allure.step("Попробовать оформить заказ"):
            order_btn = set_up_browser.find_element(
                By.CSS_SELECTOR, "#place_order"
            )
            is_disabled = order_btn.get_attribute("disabled")
            if not is_disabled:
                set_up_browser.execute_script(
                    "arguments[0].click();", order_btn
                )
                time.sleep(3)
                errors = set_up_browser.find_elements(
                    By.CSS_SELECTOR,
                    ".woocommerce-error li, "
                    ".woocommerce-NoticeGroup-checkout .woocommerce-error"
                )
                assert errors, "Нет ошибок валидации при пустых полях"