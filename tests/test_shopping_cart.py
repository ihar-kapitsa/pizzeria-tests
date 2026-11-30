import time

import allure
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.cart_actions import CartActions
from actions.main_page_actions import MainPageActions
from actions.product_actions import ProductActions


@allure.feature("Корзина")
class TestCartPage:

    # TC-20
    @allure.story("TC-20 Переход в корзину")
    def test_go_to_cart(self, set_up_browser):
        main = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            main.open_main_page()

        with allure.step("Кликнуть по ссылке корзины"):
            cart_link = set_up_browser.find_element(
                By.CSS_SELECTOR, ".cart-contents"
            )
            set_up_browser.execute_script("arguments[0].click();", cart_link)
            WebDriverWait(set_up_browser, 10).until(EC.url_contains("/cart"))

        with allure.step("Проверить URL корзины"):
            assert "/cart" in set_up_browser.current_url

    # TC-21
    @allure.story("TC-21 Добавленная пицца отображается в корзине")
    def test_added_pizza_shown_in_cart(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            main.open_main_page()

        with allure.step("Добавить первую пиццу"):
            pizza = main.get_first_pizza()
            title = main.get_pizza_title(pizza)
            main.hover_pizza(pizza)
            btn = main.get_add_to_cart_button(pizza)
            main.click_add_to_cart(btn)
            time.sleep(3)

        with allure.step("Перейти в корзину и сравнить название"):
            cart.open_cart()
            row = cart.get_cart_rows()[0]
            cart_title = cart.get_row_title(row)
            assert title == cart_title, f"{title!r} != {cart_title!r}"

    # TC-22
    @allure.story("TC-22 Количество = 1")
    def test_cart_quantity_is_one(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            btn = main.get_add_to_cart_button(pizza)
            main.click_add_to_cart(btn)
            time.sleep(3)

        with allure.step("Проверить количество в корзине"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert rows
            qty = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            assert qty == 1

    # TC-23
    @allure.story("TC-23 Изменение количества на 3")
    def test_change_cart_quantity(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            btn = main.get_add_to_cart_button(pizza)
            main.click_add_to_cart(btn)
            time.sleep(3)

        with allure.step("Изменить количество на 3"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 3)

        with allure.step("Проверить, что количество = 3"):
            rows = cart.get_cart_rows()
            qty = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            assert qty == 3

    # TC-24
    @allure.story("TC-24 Пересчёт суммы после изменения количества")
    def test_cart_total_after_quantity_change(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу и запомнить цену"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            price = main.get_pizza_price(pizza)
            main.hover_pizza(pizza)
            btn = main.get_add_to_cart_button(pizza)
            main.click_add_to_cart(btn)
            time.sleep(3)

        with allure.step("Изменить количество на 3"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 3)

        with allure.step("Проверить подытог и итог"):
            rows = cart.get_cart_rows()
            subtotal = cart.get_row_subtotal(rows[0])
            total = cart.get_cart_total()
            expected = price * 3
            assert abs(subtotal - expected) < 0.01
            assert abs(total - expected) < 0.01

    # TC-25
    @allure.story("TC-25 Удаление позиции")
    def test_remove_item_from_cart(self, set_up_browser):
        product = ProductActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу с опцией"):
            product.open_pizza_details()
            product.select_border("сырный")
            product.click_single_add_to_cart()

        with allure.step("Удалить позицию"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert rows
            cart.remove_cart_item(rows[0])

        with allure.step("Проверить, что позиция удалена"):
            assert not cart.get_cart_rows()

    # TC-26
    @allure.story("TC-26 Пересчёт суммы после удаления")
    def test_cart_total_after_removing_item(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить первую пиццу"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Переключить слайдер и добавить вторую"):
            next_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-next")
            ActionChains(set_up_browser).move_to_element(next_btn).click().perform()
            time.sleep(2)
            pizza2 = main.get_first_pizza()
            main.hover_pizza(pizza2)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza2))
            time.sleep(3)

        with allure.step("Удалить первую позицию"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert len(rows) == 2
            cart.remove_cart_item(rows[0])

        with allure.step("Проверить пересчёт суммы"):
            rows_after = cart.get_cart_rows()
            assert len(rows_after) == 1
            total = cart.get_cart_total()
            subtotal = cart.get_row_subtotal(rows_after[0])
            assert abs(total - subtotal) < 0.01

    # TC-27
    @allure.story("TC-27 Количество 0 удаляет позицию")
    def test_set_quantity_to_zero_removes_item(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Установить количество 0"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 0)

        with allure.step("Проверить, что корзина пуста"):
            assert not cart.get_cart_rows()
            page_text = set_up_browser.find_element(
                By.TAG_NAME, "body"
            ).text.lower()
            assert "корзина пуста" in page_text

    # TC-28
    @allure.story("TC-28 Вторая позиция сохраняется после удаления первой")
    def test_second_item_remains_after_removing_first(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить первую пиццу"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Переключить слайдер и добавить вторую"):
            next_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-next")
            ActionChains(set_up_browser).move_to_element(next_btn).click().perform()
            time.sleep(2)
            pizza2 = main.get_first_pizza()
            main.hover_pizza(pizza2)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza2))
            time.sleep(3)

        with allure.step("Запомнить вторую позицию"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            assert len(rows) == 2
            title_before = cart.get_row_title(rows[1])
            qty_before = int(
                cart.get_row_quantity_input(rows[1]).get_attribute("value")
            )

        with allure.step("Удалить первую позицию"):
            cart.remove_cart_item(rows[0])

        with allure.step("Проверить вторую позицию"):
            rows_after = cart.get_cart_rows()
            assert len(rows_after) == 1
            title_after = cart.get_row_title(rows_after[0])
            qty_after = int(
                cart.get_row_quantity_input(rows_after[0])
                .get_attribute("value")
            )
            assert title_before == title_after
            assert qty_before == qty_after

    # TC-29
    @allure.story("TC-29 Двойное изменение количества")
    def test_change_quantity_twice(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу и запомнить цену"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            price = main.get_pizza_price(pizza)
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Изменить на 3"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 3)
            rows = cart.get_cart_rows()
            assert int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            ) == 3

        with allure.step("Изменить на 2 и проверить сумму"):
            cart.update_quantity(rows[0], 2)
            rows = cart.get_cart_rows()
            assert int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            ) == 2
            assert abs(cart.get_cart_total() - price * 2) < 0.01

    # TC-30
    @allure.story("TC-30 Изменение без 'Обновить корзину' не сохраняется")
    def test_quantity_not_saved_without_update(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Изменить количество без нажатия 'Обновить'"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            qty_before = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            inp = cart.get_row_quantity_input(rows[0])
            inp.clear()
            inp.send_keys("3")
            time.sleep(0.5)

        with allure.step("Обновить страницу и проверить количество"):
            set_up_browser.refresh()
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR,
                     ".woocommerce-cart-form, .cart-empty")
                )
            )
            time.sleep(1)
            rows_after = cart.get_cart_rows()
            qty_after = int(
                cart.get_row_quantity_input(rows_after[0])
                .get_attribute("value")
            )
            assert qty_after == qty_before

    # TC-31
    @allure.story("TC-31 Сброс количества при повторном добавлении")
    def test_quantity_reset_after_readd(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу и изменить количество на 3"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 3)

        with allure.step("Удалить позицию"):
            rows = cart.get_cart_rows()
            cart.remove_cart_item(rows[0])

        with allure.step("Добавить ту же пиццу заново"):
            main.open_main_page()
            pizza2 = main.get_first_pizza()
            main.hover_pizza(pizza2)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza2))
            time.sleep(3)

        with allure.step("Проверить, что количество = 1"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            qty = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            assert qty == 1

    # TC-32
    @allure.story("TC-32 Уведомление об обновлении корзины")
    def test_notification_after_cart_update(self, set_up_browser):
        main = MainPageActions(set_up_browser)
        cart = CartActions(set_up_browser)

        with allure.step("Добавить пиццу в корзину"):
            main.open_main_page()
            pizza = main.get_first_pizza()
            main.hover_pizza(pizza)
            main.click_add_to_cart(main.get_add_to_cart_button(pizza))
            time.sleep(3)

        with allure.step("Изменить количество на 3 и обновить"):
            cart.open_cart()
            rows = cart.get_cart_rows()
            cart.update_quantity(rows[0], 3)

        with allure.step("Проверить уведомление 'Корзина обновлена'"):
            notification = cart.get_notification()
            text = notification.text.strip()
            cls = notification.get_attribute("class")
            assert "woocommerce-message" in cls or "woocommerce-info" in cls
            assert "Корзина обновлена" in text, (
                f"Ожидалось 'Корзина обновлена', получено: {text!r}"
            )

        with allure.step("Проверить, что количество = 3"):
            rows = cart.get_cart_rows()
            qty = int(
                cart.get_row_quantity_input(rows[0]).get_attribute("value")
            )
            assert qty == 3