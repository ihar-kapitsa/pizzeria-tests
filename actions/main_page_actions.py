import logging
import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.helpers import parse_price, setup_logger


class MainPageActions:
    BASE_URL = "https://pizzeria.skillbox.cc/"
    CART_URL = "https://pizzeria.skillbox.cc/cart/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("MainPageActions")

    # ------- Базовые действия -------

    @allure.step("Открыть главную страницу")
    def open_main_page(self):
        self.logger.info(f"Открытие главной страницы: {self.BASE_URL}")
        self.driver.get(self.BASE_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "li.slick-slide"))
        )
        time.sleep(1)

    @allure.step("Получить первый активный слайд")
    def get_first_pizza(self):
        return WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR,
                 "li.slick-slide.slick-active:not(.slick-cloned)")
            )
        )

    @allure.step("Получить название пиццы")
    def get_pizza_title(self, pizza):
        return pizza.find_element(By.CSS_SELECTOR, "h3").text.strip()

    @allure.step("Получить цену пиццы")
    def get_pizza_price(self, pizza):
        text = pizza.find_element(By.CSS_SELECTOR, "span.price").text
        return parse_price(text)

    @allure.step("Навести курсор на пиццу")
    def hover_pizza(self, pizza):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", pizza
        )
        time.sleep(0.5)
        item_img = pizza.find_element(By.CSS_SELECTOR, ".item-img")
        ActionChains(self.driver).move_to_element(item_img).pause(0.5).perform()
        time.sleep(1)

    @allure.step("Получить кнопку 'В корзину'")
    def get_add_to_cart_button(self, pizza):
        return WebDriverWait(pizza, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "a.add_to_cart_button")
            )
        )

    @allure.step("Клик по кнопке 'В корзину'")
    def click_add_to_cart(self, button):
        self.driver.execute_script("arguments[0].click();", button)

    @allure.step("Получить сумму корзины")
    def get_cart_total(self):
        el = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".cart-contents"))
        )
        text = el.text.strip()
        try:
            return parse_price(text)
        except AssertionError:
            return 0.0

    @allure.step("Перейти в корзину")
    def open_cart(self):
        self.driver.get(self.CART_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-cart-form, .cart-empty")
            )
        )
        time.sleep(1)

    @allure.step("Проверить видимость кнопки через CSS")
    def is_button_visible(self, button) -> bool:
        opacity = button.value_of_css_property("opacity")
        visibility = button.value_of_css_property("visibility")
        display = button.value_of_css_property("display")
        return (
            button.is_displayed()
            and opacity not in ("0", "0.0")
            and visibility != "hidden"
            and display != "none"
        )