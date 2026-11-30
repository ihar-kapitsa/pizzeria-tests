import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.helpers import parse_price, setup_logger


class MenuActions:
    BASE_URL = "https://pizzeria.skillbox.cc/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("MenuActions")

    @allure.step("Открыть главную страницу")
    def open_main_page(self):
        self.driver.get(self.BASE_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "li.slick-slide, .site-content")
            )
        )
        time.sleep(1)

    @allure.step("Навести курсор на 'Меню'")
    def hover_menu(self):
        trigger = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 "//li[contains(@class, 'menu-item-has-children')]"
                 "/a[contains(normalize-space(.), 'Меню')]")
            )
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", trigger
        )
        time.sleep(0.5)
        ActionChains(self.driver).move_to_element(trigger).pause(0.5).perform()
        time.sleep(1)

    @allure.step("Клик по 'Десерты' в подменю")
    def click_desserts_in_dropdown(self):
        link = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR,
                 ".sub-menu a[href*='deserts'], "
                 ".sub-menu a[href*='desserts'], "
                 ".sub-menu a[href*='desert']")
            )
        )
        self.driver.execute_script("arguments[0].click();", link)
        WebDriverWait(self.driver, 10).until(EC.url_contains("/deserts"))
        time.sleep(1)

    @allure.step("Получить цены товаров на странице")
    def get_product_prices(self):
        prices = []
        for el in self.driver.find_elements(By.CSS_SELECTOR, "span.price"):
            try:
                text = el.text.strip()
                if text:
                    prices.append(parse_price(text))
            except Exception:
                continue
        return prices

    @allure.step("Добавить первый десерт с ценой ≤ {max_price}")
    def add_first_dessert_to_cart(self, max_price=135):
        products = self.driver.find_elements(By.CSS_SELECTOR, "li.product")
        for product in products:
            try:
                price_el = product.find_element(By.CSS_SELECTOR, "span.price")
                price = parse_price(price_el.text)
            except Exception:
                continue
            if price <= max_price:
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});", product
                )
                time.sleep(0.5)
                ActionChains(self.driver).move_to_element(product).perform()
                time.sleep(1)
                btn = product.find_element(
                    By.CSS_SELECTOR, "a.add_to_cart_button"
                )
                self.driver.execute_script("arguments[0].click();", btn)
                time.sleep(3)
                self.logger.info(f"Добавлен десерт с ценой {price}")
                return price
        raise AssertionError(f"Десерт с ценой ≤ {max_price} не найден")