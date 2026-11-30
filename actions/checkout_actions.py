import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.helpers import setup_logger


class CheckoutActions:
    CHECKOUT_URL = "https://pizzeria.skillbox.cc/checkout/"
    CART_URL = "https://pizzeria.skillbox.cc/cart/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("CheckoutActions")

    @allure.step("Открыть страницу оформления заказа")
    def open_checkout(self):
        self.driver.get(self.CHECKOUT_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "form.checkout, form.woocommerce-checkout")
            )
        )
        time.sleep(2)

    @allure.step("Заполнить данные доставки")
    def fill_checkout_form(self):
        fields = {
            "#billing_first_name, input[name='billing_first_name']": "Иван",
            "#billing_last_name, input[name='billing_last_name']": "Иванов",
            "#billing_address_1, input[name='billing_address_1']": "ул. Ленина, д. 1",
            "#billing_city, input[name='billing_city']": "Москва",
            "#billing_postcode, input[name='billing_postcode']": "101000",
            "#billing_phone, input[name='billing_phone']": "+79991234567",
        }
        for selector, value in fields.items():
            els = self.driver.find_elements(By.CSS_SELECTOR, selector)
            if els:
                els[0].clear()
                els[0].send_keys(value)

        state_els = self.driver.find_elements(
            By.CSS_SELECTOR,
            "#billing_state, select[name='billing_state'], "
            "input[name='billing_state']"
        )
        if state_els:
            state = state_els[0]
            if state.tag_name == "select":
                sel = Select(state)
                options = [o for o in sel.options if o.get_attribute("value")]
                if options:
                    sel.select_by_value(options[0].get_attribute("value"))
            else:
                state.clear()
                state.send_keys("Московская область")

        self.logger.info("Данные доставки заполнены")

    @allure.step("Выбрать оплату 'при доставке'")
    def select_payment_on_delivery(self):
        cod = self.driver.find_elements(
            By.CSS_SELECTOR,
            "input#payment_method_cod, input[value='cod'], "
            "input[value*='cod'], input[name='payment_method'][value*='cash']"
        )
        if cod:
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", cod[0]
            )
            time.sleep(0.5)
            ActionChains(self.driver).move_to_element(cod[0]).click().perform()
            time.sleep(1)
            return cod[0]

        labels = self.driver.find_elements(
            By.XPATH,
            "//label[contains(., 'при доставке') or contains(., 'При доставке')]"
        )
        if labels:
            self.driver.execute_script("arguments[0].click();", labels[0])
            time.sleep(1)
            return labels[0]

        raise AssertionError("Способ оплаты 'при доставке' не найден")

    @allure.step("Принять условия")
    def accept_terms(self):
        terms = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input#terms"))
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", terms
        )
        time.sleep(0.5)
        if not terms.is_selected():
            self.driver.execute_script("arguments[0].click();", terms)
            time.sleep(0.5)
        assert terms.is_selected(), "Чекбокс с условиями не установлен"

    @allure.step("Подтвердить заказ")
    def place_order(self):
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR,
                 "#place_order, button[name='woocommerce_checkout_place_order']")
            )
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", btn
        )
        time.sleep(0.5)
        self.driver.execute_script("arguments[0].click();", btn)
        WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR,
                 ".woocommerce-order, .woocommerce-thankyou-order-received")
            )
        )
        time.sleep(2)
        self.logger.info("Заказ оформлен")

    @allure.step("Открыть корзину")
    def open_cart(self):
        self.driver.get(self.CART_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-cart-form, .cart-empty")
            )
        )
        time.sleep(1)