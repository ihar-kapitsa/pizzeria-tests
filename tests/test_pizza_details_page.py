import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.main_page_actions import MainPageActions
from actions.product_actions import ProductActions
from utils.helpers import parse_price


@allure.feature("Страница деталей пиццы")
class TestPizzaDetailsPage:

    # TC-11
    @allure.story("TC-11 Переход на страницу деталей по клику на картинку")
    def test_click_pizza_image_opens_details(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        product = ProductActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            main.open_main_page()

        with allure.step("Запомнить название пиццы в слайдере"):
            pizza = main.get_first_pizza()
            title_in_slider = main.get_pizza_title(pizza)

        with allure.step("Кликнуть по картинке пиццы"):
            image_link = product.get_image_link(pizza)
            set_up_browser.execute_script("arguments[0].click();", image_link)
            WebDriverWait(set_up_browser, 10).until(
                EC.url_contains("/product/")
            )

        with allure.step("Проверить, что открылась страница этой пиццы"):
            title_on_details = product.get_product_title()
            assert (
                title_in_slider in title_on_details
                or title_on_details in title_in_slider
            ), f"Открылась не та пицца: {title_in_slider!r} vs {title_on_details!r}"

    # TC-12
    @allure.story("TC-12 Отображение опций борта")
    def test_pizza_details_shows_options(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Получить список опций борта"):
            select = product.get_border_select()
            options = [o.text.strip() for o in select.options]

        with allure.step("Проверить наличие опций"):
            assert len(options) >= 3, f"Мало опций: {options}"
            joined = " ".join(options).lower()
            assert "сырный" in joined
            assert "колбасный" in joined

    # TC-13
    @allure.story("TC-13 Выбор опции 'сырный борт'")
    def test_select_cheese_border_option(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Выбрать 'сырный борт'"):
            selected = product.select_border("сырный")

        with allure.step("Проверить, что выбран 'сырный борт'"):
            assert "сырный" in selected.lower()

    # TC-14
    @allure.story("TC-14 Добавление пиццы с опцией в корзину")
    def test_add_pizza_with_option_to_cart(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Выбрать 'сырный борт'"):
            product.select_border("сырный")

        with allure.step("Нажать 'В корзину'"):
            product.click_single_add_to_cart()

        with allure.step("Перейти в корзину и проверить опцию"):
            product.open_cart()
            cart_html = set_up_browser.find_element(
                By.CSS_SELECTOR, ".woocommerce-cart-form"
            ).get_attribute("outerHTML")
            assert "сырный" in cart_html.lower()

    # TC-15
    @allure.story("TC-15 Отсутствие дополнительной навигации на странице деталей")
    def test_no_extra_navigation_on_product_page(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        product = ProductActions(set_up_browser)

        with allure.step("Открыть главную и посчитать хлебные крошки"):
            main.open_main_page()
            main_breadcrumbs = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                ".woocommerce-breadcrumb, .breadcrumb, nav.breadcrumbs"
            )
            main_count = len([b for b in main_breadcrumbs if b.is_displayed()])

        with allure.step("Перейти на страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Проверить, что крошек стало не больше"):
            details_breadcrumbs = set_up_browser.find_elements(
                By.CSS_SELECTOR,
                ".woocommerce-breadcrumb, .breadcrumb, nav.breadcrumbs"
            )
            details_count = len([b for b in details_breadcrumbs if b.is_displayed()])
            assert details_count == main_count, (
                f"На странице деталей {details_count} хлебных крошек, "
                f"а на главной {main_count}"
            )

    # TC-16
    @allure.story("TC-16 Только одна опция борта может быть выбрана")
    def test_only_one_border_option_can_be_selected(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Выбрать 'сырный', затем 'колбасный'"):
            product.select_border("сырный")
            product.select_border("колбасный")

        with allure.step("Проверить, что выбрана ровно одна опция"):
            select = product.get_border_select()
            selected = [o.text for o in select.options if o.is_selected()]
            assert len(selected) == 1
            assert "колбасный" in selected[0].lower()

    # TC-17
    @allure.story("TC-17 Сброс опции после добавления в корзину")
    def test_border_reset_after_adding_to_cart(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()
            product_url = set_up_browser.current_url

        with allure.step("Выбрать 'сырный борт'"):
            product.select_border("сырный")
            select = product.get_border_select()
            before = [o.text for o in select.options if o.is_selected()]
            assert before

        with allure.step("Добавить в корзину"):
            product.click_single_add_to_cart()

        with allure.step("Вернуться на страницу товара"):
            set_up_browser.get(product_url)
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "select#board_pack")
                )
            )
            time.sleep(1)

        with allure.step("Проверить, что опция сброшена"):
            select_after = product.get_border_select()
            after = [o.text for o in select_after.options if o.is_selected()]
            first_option = select_after.options[0].text
            assert len(after) == 1
            assert after[0] == first_option, (
                f"Опция не сбросилась: {after[0]!r}, ожидалось {first_option!r}"
            )

    # TC-18
    @allure.story("TC-18 Стоимость опции учтена в цене в корзине")
    def test_border_price_added_to_cart_total(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Запомнить базовую цену"):
            base_price = product.get_base_price()

        with allure.step("Получить стоимость опции 'сырный борт'"):
            select = product.get_border_select()
            border_price = None
            for opt in select.options:
                if "сырный" in opt.text.lower():
                    border_price = float(opt.get_attribute("value"))
                    break
            assert border_price is not None

        with allure.step("Выбрать 'сырный' и добавить в корзину"):
            product.select_border("сырный")
            product.click_single_add_to_cart()

        with allure.step("Проверить итоговую цену в корзине"):
            product.open_cart()
            total_el = set_up_browser.find_element(
                By.CSS_SELECTOR, ".order-total .amount, .order-total"
            )
            cart_total = parse_price(total_el.text)
            expected = base_price + border_price
            assert abs(cart_total - expected) < 0.01, (
                f"Ожидалось {expected}, получено {cart_total}"
            )

    # TC-19
    @allure.story("TC-19 Уведомление после добавления из деталей")
    def test_notification_after_add_to_cart_from_details(self, set_up_browser):
        product = ProductActions(set_up_browser)

        with allure.step("Открыть страницу деталей пиццы"):
            product.open_pizza_details()

        with allure.step("Запомнить название товара"):
            product_title = product.get_product_title()

        with allure.step("Нажать 'В корзину'"):
            product.click_single_add_to_cart()

        with allure.step("Проверить уведомление"):
            notification = product.get_notification()
            text = notification.text.strip()
            cls = notification.get_attribute("class")
            assert "woocommerce-message" in cls
            assert product_title in text, (
                f"В уведомлении нет названия товара: {text!r}"
            )

        with allure.step("Проверить наличие ссылки на корзину"):
            links = notification.find_elements(By.CSS_SELECTOR, "a")
            hrefs = [a.get_attribute("href") for a in links]
            assert any(
                h and ("/cart" in h or "/checkout" in h) for h in hrefs
            ), f"Нет ссылки на корзину: {hrefs}"