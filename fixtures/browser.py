import logging

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from utils.helpers import setup_logger


@pytest.fixture
def set_up_browser():
    logger = setup_logger("browser")
    options = Options()
    options.add_argument("--disable-autofill")
    options.add_argument("--disable-features=AutofillServerCommunication")
    options.add_experimental_option("prefs", {
        "autofill.profile_enabled": False,
        "autofill.credit_card_enabled": False,
    })

    logger.info("Запуск браузера Chrome")
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()

    yield driver

    logger.info("Закрытие браузера")
    driver.quit()