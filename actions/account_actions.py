import time
import uuid

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.helpers import setup_logger


class AccountActions:
    BASE_URL = "https://pizzeria.skillbox.cc/"
    ACCOUNT_URL = "https://pizzeria.skillbox.cc/my-account/"
    CHECKOUT_URL = "https://pizzeria.skillbox.cc/checkout/"
    CART_URL = "https://pizzeria.skillbox.cc/cart/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("AccountActions")

    def unique_email(self) -> str:
        return f"test_{uuid.uuid4().hex[:8]}@ex.com"

    def unique_username(self) -> str:
        return f"testuser_{uuid.uuid4().hex[:8]}"

    @allure.step("Открыть главную страницу")
    def open_main_page(self):
        self.driver.get(self.BASE_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "li.slick-slide, .site-content")
            )
        )
        time.sleep(1)

    @allure.step("Добавить первую пиццу в корзину")
    def add_first_pizza_to_cart(self):
        pizza = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR,
                 "li.slick-slide.slick-active:not(.slick-cloned)")
            )
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", pizza
        )
        time.sleep(0.5)
        ActionChains(self.driver).move_to_element(pizza).perform()
        time.sleep(1)
        btn = pizza.find_element(By.CSS_SELECTOR, "a.add_to_cart_button")
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)

    @allure.step("Открыть страницу 'Мой аккаунт'")
    def open_account_page(self):
        self.driver.get(self.ACCOUNT_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR,
                 "form.login, form.register, .woocommerce-MyAccount-content")
            )
        )
        time.sleep(1)

    @allure.step("Открыть корзину")
    def open_cart(self):
        self.driver.get(self.CART_URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".woocommerce-cart-form, .cart-empty")
            )
        )
        time.sleep(1)

    @allure.step("Зарегистрировать нового пользователя")
    def register_user(self) -> str:
        self.open_account_page()

        register_btns = self.driver.find_elements(
            By.XPATH,
            "//button[contains(., 'Зарегистрироваться')]"
            " | //a[contains(., 'Зарегистрироваться')]"
        )
        if register_btns and not self.driver.find_elements(
            By.CSS_SELECTOR, "form.register, form.woocommerce-form-register"
        ):
            self.driver.execute_script("arguments[0].click();", register_btns[0])
            time.sleep(2)

        form = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR,
                 "form.register, form.woocommerce-form-register")
            )
        )

        email = self.unique_email()
        password = "TestPass123!"

        email_input = form.find_element(
            By.CSS_SELECTOR, "input[type='email'], input[name='email']"
        )
        email_input.clear()
        email_input.send_keys(email)

        password_input = form.find_element(
            By.CSS_SELECTOR, "input[type='password'], input[name='password']"
        )
        password_input.clear()
        password_input.send_keys(password)

        username_inputs = form.find_elements(
            By.CSS_SELECTOR, "input[name='username']"
        )
        if username_inputs:
            username_inputs[0].clear()
            username_inputs[0].send_keys(self.unique_username())

        submit = form.find_element(
            By.CSS_SELECTOR, "button[type='submit'], input[type='submit']"
        )
        self.driver.execute_script("arguments[0].click();", submit)
        time.sleep(5)

        self.logger.info(f"Зарегистрирован: {email}")
        return email