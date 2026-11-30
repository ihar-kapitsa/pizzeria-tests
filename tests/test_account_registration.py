import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.account_actions import AccountActions


@allure.feature("Аккаунт и регистрация")
class TestAccountRegistration:

    # TC-41
    @allure.story("TC-41 Checkout требует авторизации")
    def test_checkout_requires_login(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            acc.open_main_page()
            acc.add_first_pizza_to_cart()

        with allure.step("Перейти на checkout"):
            set_up_browser.get(acc.CHECKOUT_URL)
            time.sleep(2)

        with allure.step("Проверить, что сайт предлагает авторизацию"):
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text.lower()
            has_msg = (
                "войти" in page_text
                or "авторизова" in page_text
                or "login" in page_text
                or "logged in" in page_text
            )
            has_form = bool(set_up_browser.find_elements(
                By.CSS_SELECTOR, "form.login, form.woocommerce-form-login"
            ))
            assert has_msg or has_form

    # TC-42
    @allure.story("TC-42 Переход в 'Мой аккаунт'")
    def test_go_to_my_account(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Открыть главную"):
            acc.open_main_page()

        with allure.step("Кликнуть 'Мой аккаунт'"):
            link = WebDriverWait(set_up_browser, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH,
                     "//a[contains(@href, 'my-account') "
                     "or contains(., 'Мой аккаунт')]")
                )
            )
            set_up_browser.execute_script("arguments[0].click();", link)
            WebDriverWait(set_up_browser, 10).until(
                EC.url_contains("my-account")
            )

        with allure.step("Проверить URL"):
            assert "my-account" in set_up_browser.current_url.lower()

    # TC-43
    @allure.story("TC-43 Кнопка 'Зарегистрироваться' отображается")
    def test_register_button_exists(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Открыть 'Мой аккаунт'"):
            acc.open_account_page()

        with allure.step("Найти кнопку 'Зарегистрироваться'"):
            btns = set_up_browser.find_elements(
                By.XPATH,
                "//button[contains(., 'Зарегистрироваться')]"
                " | //input[@value='Зарегистрироваться']"
                " | //a[contains(., 'Зарегистрироваться')]"
            )
            visible = [b for b in btns if b.is_displayed()]
            assert visible

    # TC-44
    @allure.story("TC-44 Открытие формы регистрации")
    def test_open_registration_form(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Открыть 'Мой аккаунт'"):
            acc.open_account_page()

        with allure.step("Открыть форму регистрации"):
            btns = set_up_browser.find_elements(
                By.XPATH,
                "//button[contains(., 'Зарегистрироваться')]"
                " | //a[contains(., 'Зарегистрироваться')]"
            )
            if btns:
                set_up_browser.execute_script(
                    "arguments[0].click();", btns[0]
                )
                time.sleep(2)

        with allure.step("Проверить наличие полей email и password"):
            form = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                "form.register, form.woocommerce-form-register"
            )
            assert form
            f = form[0]
            assert f.find_elements(
                By.CSS_SELECTOR, "input[type='email'], input[name='email']"
            )
            assert f.find_elements(
                By.CSS_SELECTOR,
                "input[type='password'], input[name='password']"
            )

    # TC-45
    @allure.story("TC-45 Успешная регистрация")
    def test_successful_registration(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Зарегистрировать нового пользователя"):
            email = acc.register_user()

        with allure.step("Проверить успех регистрации"):
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text.lower()
            success = (
                "my-account" in set_up_browser.current_url
                or "выйти" in page_text
                or "logout" in page_text
            )
            assert success, f"Регистрация не прошла: {email}"

    # TC-46
    @allure.story("TC-46 Статус 'залогинен' после регистрации")
    def test_logged_in_after_registration(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Зарегистрировать пользователя"):
            acc.register_user()

        with allure.step("Перейти в 'Мой аккаунт'"):
            set_up_browser.get(acc.ACCOUNT_URL)
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR,
                     ".woocommerce-MyAccount-content, "
                     ".woocommerce-MyAccount-navigation")
                )
            )
            time.sleep(1)

        with allure.step("Проверить статус авторизации"):
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text.lower()
            has_logout = "выйти" in page_text or "logout" in page_text
            has_nav = bool(set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-MyAccount-navigation"
            ))
            login_form = set_up_browser.find_elements(
                By.CSS_SELECTOR, "form.login"
            )
            assert has_logout or has_nav
            assert not login_form

    # TC-47
    @allure.story("TC-47 Товар сохраняется в корзине после регистрации")
    def test_cart_preserved_after_registration(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            acc.open_main_page()
            acc.add_first_pizza_to_cart()

        with allure.step("Запомнить товар в корзине"):
            acc.open_cart()
            rows = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            assert rows
            title_before = rows[0].find_element(
                By.CSS_SELECTOR, ".product-name a"
            ).text.strip()

        with allure.step("Зарегистрироваться"):
            acc.register_user()

        with allure.step("Проверить, что товар в корзине"):
            acc.open_cart()
            rows_after = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            assert rows_after
            title_after = rows_after[0].find_element(
                By.CSS_SELECTOR, ".product-name a"
            ).text.strip()
            assert title_before == title_after

    # TC-48
    @allure.story("TC-48 Товар сохраняется после отмены авторизации")
    def test_cart_preserved_after_checkout_cancel(self, set_up_browser):
        acc = AccountActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            acc.open_main_page()
            acc.add_first_pizza_to_cart()

        with allure.step("Запомнить товар"):
            acc.open_cart()
            rows = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            assert rows
            title_before = rows[0].find_element(
                By.CSS_SELECTOR, ".product-name a"
            ).text.strip()

        with allure.step("Перейти на checkout"):
            set_up_browser.get(acc.CHECKOUT_URL)
            time.sleep(2)

        with allure.step("Вернуться на главную (отмена)"):
            set_up_browser.get(acc.BASE_URL)
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "li.slick-slide, .site-content")
                )
            )

        with allure.step("Проверить, что товар сохранился"):
            acc.open_cart()
            rows_after = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            assert rows_after
            title_after = rows_after[0].find_element(
                By.CSS_SELECTOR, ".product-name a"
            ).text.strip()
            assert title_before == title_after