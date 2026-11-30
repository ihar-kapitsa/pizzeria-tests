import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.cart_actions import CartActions
from actions.menu_actions import MenuActions
from utils.helpers import parse_price


@allure.feature("Меню и десерты")
class TestMenuDesserts:

    # TC-33
    @allure.story("TC-33 Переход в раздел 'Меню'")
    def test_go_to_menu(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            menu.open_main_page()

        with allure.step("Перейти на страницу 'Меню'"):
            menu_link = WebDriverWait(set_up_browser, 10).until(
                EC.element_to_be_clickable(
                    (By.XPATH,
                     "//a[contains(normalize-space(.), 'Меню') "
                     "and not(contains(@href, '#'))]")
                )
            )
            set_up_browser.execute_script("arguments[0].click();", menu_link)
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR,
                     ".woocommerce-products-header, h1, li.product")
                )
            )

        with allure.step("Проверить URL/Title"):
            url = set_up_browser.current_url.lower()
            title = set_up_browser.title.lower()
            assert "menu" in url or "меню" in title

    # TC-34
    @allure.story("TC-34 Наличие выпадающего списка разделов")
    def test_menu_has_category_dropdown(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть главную"):
            menu.open_main_page()

        with allure.step("Навести на 'Меню'"):
            menu.hover_menu()

        with allure.step("Проверить, что подменю отображается"):
            items = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".sub-menu li a"
            )
            visible = [i for i in items if i.is_displayed()]
            assert visible, "Подменю не раскрылось"

    # TC-35
    @allure.story("TC-35 Выбор раздела 'Десерты'")
    def test_select_desserts_category(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть главную и навести на 'Меню'"):
            menu.open_main_page()
            menu.hover_menu()

        with allure.step("Кликнуть 'Десерты'"):
            menu.click_desserts_in_dropdown()

        with allure.step("Проверить, что на странице только десерты"):
            products = set_up_browser.find_elements(
                By.CSS_SELECTOR, "li.product"
            )
            assert products
            titles = [
                p.find_element(
                    By.CSS_SELECTOR, "h3, .woocommerce-loop-product__title"
                ).text
                for p in products
            ]
            joined = " ".join(titles).lower()
            assert "пицца" not in joined
            assert "напиток" not in joined and "напитки" not in joined

    # TC-36
    @allure.story("TC-36 Фильтр по цене 140 руб.")
    def test_set_price_filter_to_140(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть страницу десертов"):
            menu.open_main_page()
            menu.hover_menu()
            menu.click_desserts_in_dropdown()

        with allure.step("Найти ползунок фильтра"):
            slider = WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".price_slider.ui-slider")
                )
            )
            set_up_browser.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", slider
            )
            time.sleep(1)
            right_handle = slider.find_elements(
                By.CSS_SELECTOR, ".ui-slider-handle"
            )[1]

        with allure.step("Перетащить правый ползунок до 140"):
            ActionChains(set_up_browser) \
                .move_to_element(right_handle) \
                .click_and_hold(right_handle) \
                .perform()
            while True:
                current = float(set_up_browser.find_element(
                    By.CSS_SELECTOR, "input[name='max_price']"
                ).get_attribute("value"))
                if current <= 140:
                    break
                ActionChains(set_up_browser).move_by_offset(-10, 0).perform()
                time.sleep(0.3)
            ActionChains(set_up_browser).release().perform()
            time.sleep(2)

        with allure.step("Применить фильтр"):
            for btn in set_up_browser.find_elements(
                By.CSS_SELECTOR,
                ".price_slider_amount button, .widget_price_filter button"
            ):
                if btn.is_displayed():
                    set_up_browser.execute_script(
                        "arguments[0].click();", btn
                    )
                    time.sleep(2)
                    break

        with allure.step("Проверить, что нет товаров дороже 140"):
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "li.product")
                )
            )
            prices = menu.get_product_prices()
            expensive = [p for p in prices if p > 140]
            assert not expensive, f"Остались товары дороже 140: {expensive}"

    # TC-37
    @allure.story("TC-37 Добавление дешёвого десерта в корзину")
    def test_add_cheap_dessert_to_cart(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть страницу десертов"):
            menu.open_main_page()
            menu.hover_menu()
            menu.click_desserts_in_dropdown()

        with allure.step("Добавить десерт ≤ 135 руб."):
            price = menu.add_first_dessert_to_cart(max_price=135)

        with allure.step("Проверить счётчик корзины"):
            cart_text = set_up_browser.find_element(
                By.CSS_SELECTOR, ".cart-contents"
            ).text
            assert "0,00" not in cart_text, "Корзина пуста"

    # TC-38
    @allure.story("TC-38 Два разных десерта в корзине")
    def test_add_multiple_different_desserts_to_cart(self, set_up_browser):
        menu = MenuActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Открыть страницу десертов"):
            menu.open_main_page()
            menu.hover_menu()
            menu.click_desserts_in_dropdown()

        with allure.step("Найти десерты ≤ 135 руб."):
            products = WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "li.product")
                )
            )
            cheap = []
            for p in products:
                try:
                    title = p.find_element(By.CSS_SELECTOR, "h3").text.strip()
                    price = parse_price(
                        p.find_element(By.CSS_SELECTOR, "span.price").text
                    )
                except Exception:
                    continue
                if price <= 135:
                    cheap.append((p, title, price))
            assert len(cheap) >= 2

        with allure.step("Добавить первые два десерта"):
            added = []
            for product, title, price in cheap[:2]:
                set_up_browser.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});", product
                )
                time.sleep(0.5)
                ActionChains(set_up_browser).move_to_element(product).perform()
                time.sleep(1)
                btn = product.find_element(
                    By.CSS_SELECTOR, "a.add_to_cart_button"
                )
                set_up_browser.execute_script("arguments[0].click();", btn)
                time.sleep(3)
                added.append((title, price))

        with allure.step("Проверить 2 позиции в корзине"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert len(rows) == 2
            cart_text = set_up_browser.find_element(
                By.CSS_SELECTOR, ".woocommerce-cart-form"
            ).text
            for title, _ in added:
                assert title in cart_text

    # TC-39
    @allure.story("TC-39 Цена в списке = цена на странице деталей")
    def test_dessert_price_matches_between_list_and_details(self, set_up_browser):
        menu = MenuActions(set_up_browser)

        with allure.step("Открыть страницу десертов"):
            menu.open_main_page()
            menu.hover_menu()
            menu.click_desserts_in_dropdown()

        with allure.step("Найти десерт ≤ 135 руб."):
            products = WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "li.product")
                )
            )
            target = None
            for p in products:
                try:
                    price = parse_price(
                        p.find_element(By.CSS_SELECTOR, "span.price").text
                    )
                except Exception:
                    continue
                if price <= 135:
                    target = (p, price)
                    break
            assert target
            target_product, price_in_list = target

        with allure.step("Перейти на страницу деталей"):
            link = target_product.find_element(
                By.CSS_SELECTOR,
                "a.collection_title, a[href*='/product/']"
            )
            set_up_browser.execute_script("arguments[0].click();", link)
            WebDriverWait(set_up_browser, 10).until(
                EC.url_contains("/product/")
            )
            time.sleep(1)
            price_on_details = parse_price(
                set_up_browser.find_element(
                    By.CSS_SELECTOR, ".summary .price, p.price"
                ).text
            )

        with allure.step("Сравнить цены"):
            assert abs(price_in_list - price_on_details) < 0.01

    # TC-40
    @allure.story("TC-40 Повторное добавление одного десерта невозможно")
    def test_cannot_add_same_dessert_twice(self, set_up_browser):
        menu = MenuActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Открыть страницу десертов"):
            menu.open_main_page()
            menu.hover_menu()
            menu.click_desserts_in_dropdown()

        with allure.step("Найти десерт ≤ 135 руб. и добавить"):
            products = WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "li.product")
                )
            )
            target = None
            for p in products:
                try:
                    price = parse_price(
                        p.find_element(By.CSS_SELECTOR, "span.price").text
                    )
                except Exception:
                    continue
                if price <= 135:
                    target = p
                    break
            assert target
            set_up_browser.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", target
            )
            time.sleep(0.5)
            ActionChains(set_up_browser).move_to_element(target).perform()
            time.sleep(1)
            btn = target.find_element(By.CSS_SELECTOR, "a.add_to_cart_button")
            set_up_browser.execute_script("arguments[0].click();", btn)
            time.sleep(3)

        with allure.step("Проверить, что кнопка сменилась на 'Подробнее'"):
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "a.added_to_cart")
                )
            )
            add_buttons = target.find_elements(
                By.CSS_SELECTOR, "a.add_to_cart_button"
            )
            visible = [b for b in add_buttons if b.is_displayed()]
            assert not visible, "Кнопка 'В корзину' осталась видимой"

        with allure.step("Проверить 1 позицию с количеством 1"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert len(rows) == 1
            qty = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            assert qty == 1