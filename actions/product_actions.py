import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.helpers import parse_price, setup_logger


class ProductActions:
    PIZZA_WITH_OPTIONS_URL = (
        "https://pizzeria.skillbox.cc/product/пицца-4-в-1/"
    )
    CART_URL = "https://pizzeria.skillbox.cc/cart/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("ProductActions")

    @allure.step("Открыть страницу деталей пиццы")
    def open_pizza_details(self):
        self.logger.info("Открытие страницы деталей пиццы")
        self.driver.get(self.PIZZA_WITH_OPTIONS_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "h1.product_title, .product_title")
            )
        )
        time.sleep(1)

    @allure.step("Получить ссылку на страницу товара")
    def get_image_link(self, pizza):
        return pizza.find_element(
            By.CSS_SELECTOR, ".item-img a[href*='/product/']"
        )

    @allure.step("Получить заголовок товара на странице деталей")
    def get_product_title(self):
        el = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "h1.product_title, .product_title")
            )
        )
        return el.text.strip()

    @allure.step("Получить Select борта")
    def get_border_select(self):
        select_el = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "select#board_pack")
            )
        )
        return Select(select_el)

    @allure.step("Выбрать борт '{option_text}'")
    def select_border(self, option_text):
        select = self.get_border_select()
        for opt in select.options:
            if option_text.lower() in opt.text.lower():
                select.select_by_visible_text(opt.text)
                time.sleep(1)
                return select.first_selected_option.text
        raise AssertionError(
            f"Опция '{option_text}' не найдена. "
            f"Доступные: {[o.text for o in select.options]}"
        )

    @allure.step("Клик 'В корзину' на странице товара")
    def click_single_add_to_cart(self):
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "button.single_add_to_cart_button")
            )
        )
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)

    @allure.step("Получить базовую цену товара")
    def get_base_price(self):
        el = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".summary .price, p.price")
            )
        )
        return parse_price(el.text)

    @allure.step("Получить уведомление после добавления в корзину")
    def get_notification(self):
        return WebDriverWait(self.driver, 15).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-message, .woocommerce-info")
            )
        )

    @allure.step("Открыть корзину")
    def open_cart(self):
        self.driver.get(self.CART_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-cart-form, .cart-empty")
            )
        )
        time.sleep(1)