import time

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.checkout_actions import CheckoutActions
from actions.main_page_actions import MainPageActions
from actions.account_actions import AccountActions
from utils.helpers import parse_price


@allure.feature("Промокоды")
class TestCoupons:

    PIZZA_URL = "https://pizzeria.skillbox.cc/product/пицца-4-в-1/"

    def _add_pizza(self, driver):
        driver.get(self.PIZZA_URL)
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button.single_add_to_cart_button")
            )
        )
        time.sleep(1)
        btn = driver.find_element(
            By.CSS_SELECTOR, "button.single_add_to_cart_button"
        )
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)

    def _apply_coupon(self, driver, code):
        coupon_input = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "input#coupon_code")
            )
        )
        coupon_input.clear()
        coupon_input.send_keys(code)
        time.sleep(0.5)
        btn = driver.find_element(
            By.CSS_SELECTOR, "button[name='apply_coupon']"
        )
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)

    # Сценарий №1
    @allure.story("Сценарий №1 Успешное применение GIVEMEHALYAVA")
    def test_coupon_givemehalyava_applies_10_percent_discount(
        self, set_up_browser
    ):
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            self._add_pizza(set_up_browser)

        with allure.step("Перейти в корзину и запомнить сумму"):
            checkout.open_cart()
            before = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )

        with allure.step("Применить промокод"):
            self._apply_coupon(set_up_browser, "GIVEMEHALYAVA")

        with allure.step("Проверить скидку 10%"):
            after = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )
            expected = before * 0.9
            assert abs(after - expected) < 0.01

    # Сценарий №2
    @allure.story("Сценарий №2 Невалидный DC120 не применяется")
    def test_coupon_dc120_does_not_apply(self, set_up_browser):
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            self._add_pizza(set_up_browser)

        with allure.step("Перейти в корзину"):
            checkout.open_cart()
            before = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )

        with allure.step("Попробовать применить DC120"):
            self._apply_coupon(set_up_browser, "DC120")

        with allure.step("Проверить, что сумма не изменилась"):
            after = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )
            assert abs(after - before) < 0.01

    # Сценарий №3
    @allure.story("Сценарий №3 Ошибка сервера при валидации купона")
    def test_coupon_server_error_does_not_apply_discount(self, set_up_browser):
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            self._add_pizza(set_up_browser)

        with allure.step("Открыть корзину"):
            checkout.open_cart()
            before = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )

        with allure.step("Заблокировать запрос на валидацию купона"):
            set_up_browser.execute_cdp_cmd("Network.enable", {})
            set_up_browser.execute_cdp_cmd(
                "Network.setBlockedURLs",
                {"urls": ["*apply_coupon*", "*wc-ajax*", "*coupon*"]}
            )

        with allure.step("Применить промокод"):
            self._apply_coupon(set_up_browser, "GIVEMEHALYAVA")

        with allure.step("Проверить, что скидка не применилась"):
            after = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )
            assert abs(after - before) < 0.01

    # Сценарий №4
    @allure.story("Сценарий №4 Промокод работает только один раз")
    def test_coupon_givemehalyava_works_only_once_per_user(
        self, set_up_browser
    ):
        acc = AccountActions(set_up_browser)
        checkout = CheckoutActions(set_up_browser)

        with allure.step("Зарегистрировать пользователя"):
            acc.register_user()

        # --- Первый заказ ---
        with allure.step("Первый заказ: добавить пиццу"):
            self._add_pizza(set_up_browser)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()

        with allure.step("Первый заказ: запомнить сумму до промокода"):
            before_first = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )

        with allure.step("Первый заказ: применить промокод"):
            self._apply_coupon(set_up_browser, "GIVEMEHALYAVA")

        with allure.step("Первый заказ: проверить скидку 10%"):
            after_first = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )
            assert abs(after_first - before_first * 0.9) < 0.01

        with allure.step("Первый заказ: оформить"):
            checkout.accept_terms()
            checkout.place_order()

        # --- Второй заказ ---
        with allure.step("Второй заказ: добавить пиццу"):
            time.sleep(3)
            self._add_pizza(set_up_browser)
            checkout.open_checkout()
            checkout.fill_checkout_form()
            checkout.select_payment_on_delivery()
            checkout.accept_terms()

        with allure.step("Второй заказ: запомнить сумму"):
            before_second = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )

        with allure.step("Второй заказ: применить промокод"):
            self._apply_coupon(set_up_browser, "GIVEMEHALYAVA")

        with allure.step("Второй заказ: проверить, что скидка не применилась"):
            after_second = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".order-total"
                ).text
            )
            assert abs(after_second - before_second) < 0.01, (
                f"Промокод применился повторно: "
                f"было {before_second}, стало {after_second}"
            )