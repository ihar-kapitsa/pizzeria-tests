import time

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.helpers import parse_price, setup_logger


class CartActions:
    CART_URL = "https://pizzeria.skillbox.cc/cart/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("CartActions")

    @allure.step("Открыть корзину")
    def open_cart(self):
        self.driver.get(self.CART_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-cart-form, .cart-empty")
            )
        )
        time.sleep(1)

    @allure.step("Получить строки товаров в корзине")
    def get_cart_rows(self):
        return self.driver.find_elements(
            By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
        )

    @allure.step("Получить название товара в строке")
    def get_row_title(self, row):
        return row.find_element(By.CSS_SELECTOR, ".product-name a").text.strip()

    @allure.step("Получить поле количества")
    def get_row_quantity_input(self, row):
        return row.find_element(By.CSS_SELECTOR, "input.qty")

    @allure.step("Получить подытог строки")
    def get_row_subtotal(self, row):
        el = row.find_element(By.CSS_SELECTOR, ".product-subtotal")
        return parse_price(el.text)

    @allure.step("Получить итоговую сумму корзины")
    def get_cart_total(self):
        el = self.driver.find_element(
            By.CSS_SELECTOR, ".order-total .amount, .order-total"
        )
        return parse_price(el.text)

    @allure.step("Изменить количество на {quantity} и обновить корзину")
    def update_quantity(self, row, quantity):
        qty_input = self.get_row_quantity_input(row)
        qty_input.clear()
        qty_input.send_keys(str(quantity))
        time.sleep(0.5)
        update_btn = self.driver.find_element(
            By.CSS_SELECTOR,
            "button[name='update_cart'], .button[name='update_cart']"
        )
        self.driver.execute_script("arguments[0].click();", update_btn)
        time.sleep(3)

    @allure.step("Удалить позицию из корзины")
    def remove_cart_item(self, row):
        rows_before = len(self.get_cart_rows())
        remove_link = row.find_element(By.CSS_SELECTOR, "a.remove")
        self.driver.execute_script("arguments[0].click();", remove_link)
        WebDriverWait(self.driver, 15).until(
            lambda d: len(self.get_cart_rows()) < rows_before
        )
        self.logger.info(
            f"Позиция удалена: было {rows_before}, "
            f"стало {len(self.get_cart_rows())}"
        )

    @allure.step("Получить уведомление об обновлении корзины")
    def get_notification(self):
        return WebDriverWait(self.driver, 15).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-message, .woocommerce-info")
            )
        )