import time

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.helpers import setup_logger


class BonusActions:
    BONUS_URL = "https://pizzeria.skillbox.cc/bonus/"

    def __init__(self, driver):
        self.driver = driver
        self.logger = setup_logger("BonusActions")

    @allure.step("Открыть страницу бонусной программы")
    def open_bonus_page(self):
        self.driver.get(self.BONUS_URL)
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#bonus_main"))
        )
        time.sleep(1)

    @allure.step("Заполнить имя '{name}'")
    def fill_name(self, name: str):
        inp = self.driver.find_element(By.CSS_SELECTOR, "input#bonus_username")
        inp.clear()
        inp.send_keys(name)

    @allure.step("Заполнить телефон '{phone}'")
    def fill_phone(self, phone: str):
        inp = self.driver.find_element(By.CSS_SELECTOR, "input#bonus_phone")
        inp.clear()
        inp.send_keys(phone)

    @allure.step("Нажать 'Оформить карту'")
    def click_submit(self):
        btn = self.driver.find_element(By.CSS_SELECTOR, "button[name='bonus']")
        self.driver.execute_script("arguments[0].click();", btn)

    @allure.step("Принять alert")
    def accept_alert(self):
        try:
            WebDriverWait(self.driver, 5).until(EC.alert_is_present())
            alert = self.driver.switch_to.alert
            text = alert.text
            alert.accept()
            self.logger.info(f"Alert: {text}")
        except Exception:
            self.logger.info("Alert не появился")

    @allure.step("Дождаться сообщения об успехе")
    def wait_success(self):
        return WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(
                (By.XPATH,
                 "//div[@id='bonus_main']//h3[contains(., 'карта оформлена')]")
            )
        )

    @allure.step("Получить сообщение из #bonus_content")
    def get_content_message(self) -> str:
        el = self.driver.find_element(By.CSS_SELECTOR, "#bonus_content")
        return el.text.strip()