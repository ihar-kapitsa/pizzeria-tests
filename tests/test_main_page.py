import re
import time

import allure
import pytest
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from actions.main_page_actions import MainPageActions


@allure.feature("Главная страница / Слайдер")
class TestPizzaSlider:

    # TC-01
    @allure.story("TC-01 Отображение слайдера")
    def test_slider_displayed(self, set_up_browser):
        with allure.step("Открыть главную страницу"):
            page = MainPageActions(set_up_browser)
            page.open_main_page()

        with allure.step("Проверить наличие слайдера"):
            slider = set_up_browser.find_elements(By.CSS_SELECTOR, ".slick-list")
            assert slider, "Слайдер с пиццами не отображается"

    # TC-02
    @allure.story("TC-02 Кнопка 'В корзину' появляется при наведении")
    def test_add_to_cart_button_appears_on_hover(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Навести курсор на первую пиццу"):
            pizza = page.get_first_pizza()
            page.hover_pizza(pizza)

        with allure.step("Проверить видимость кнопки 'В корзину'"):
            button = page.get_add_to_cart_button(pizza)
            assert page.is_button_visible(button), "Кнопка не видна при наведении"

    # TC-03
    @allure.story("TC-03 Кнопка скрыта без наведения")
    def test_add_to_cart_button_hidden_without_hover(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Проверить, что кнопка скрыта без ховера"):
            pizza = page.get_first_pizza()
            buttons = pizza.find_elements(By.CSS_SELECTOR, "a.add_to_cart_button")
            assert buttons
            for btn in buttons:
                assert not page.is_button_visible(btn), "Кнопка видна без наведения"

    # TC-04
    @allure.story("TC-04 Добавление пиццы из слайдера")
    def test_add_pizza_to_cart_from_slider(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Запомнить сумму корзины"):
            total_before = page.get_cart_total()

        with allure.step("Добавить пиццу в корзину"):
            pizza = page.get_first_pizza()
            page.hover_pizza(pizza)
            btn = page.get_add_to_cart_button(pizza)
            page.click_add_to_cart(btn)

        with allure.step("Дождаться изменения суммы"):
            WebDriverWait(set_up_browser, 15).until(
                lambda d: page.get_cart_total() != total_before
            )

    # TC-05
    @allure.story("TC-05 Переключение слайдера вправо")
    def test_slider_switch_right(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Запомнить название первой пиццы"):
            first_before = page.get_first_pizza().text

        with allure.step("Нажать кнопку 'вправо'"):
            next_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-next")
            ActionChains(set_up_browser).move_to_element(next_btn).click().perform()
            time.sleep(2)

        with allure.step("Проверить смену слайда"):
            first_after = page.get_first_pizza().text
            assert first_before != first_after, "Слайдер не переключился"

    # TC-06
    @allure.story("TC-06 Переключение слайдера влево")
    def test_slider_switch_left(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Запомнить исходное название"):
            first_initial = page.get_first_pizza().text

        with allure.step("Переключить вправо, потом влево"):
            next_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-next")
            ActionChains(set_up_browser).move_to_element(next_btn).click().perform()
            time.sleep(2)
            prev_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-prev")
            ActionChains(set_up_browser).move_to_element(prev_btn).click().perform()
            time.sleep(2)

        with allure.step("Проверить возврат к исходному слайду"):
            first_final = page.get_first_pizza().text
            assert first_initial == first_final, "Слайдер не вернулся"

    # TC-07
    @allure.story("TC-07 Добавление нескольких пицц")
    def test_add_multiple_pizzas_to_cart(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Запомнить исходную сумму"):
            total_before = page.get_cart_total()

        with allure.step("Добавить первую пиццу"):
            first = page.get_first_pizza()
            first_price = page.get_pizza_price(first)
            page.hover_pizza(first)
            btn = page.get_add_to_cart_button(first)
            page.click_add_to_cart(btn)
            WebDriverWait(set_up_browser, 15).until(
                lambda d: abs(page.get_cart_total()
                              - (total_before + first_price)) < 0.01
            )

        with allure.step("Переключить слайдер вправо"):
            next_btn = set_up_browser.find_element(By.CSS_SELECTOR, ".slick-next")
            ActionChains(set_up_browser).move_to_element(next_btn).click().perform()
            time.sleep(2)

        with allure.step("Добавить вторую пиццу"):
            second = page.get_first_pizza()
            second_price = page.get_pizza_price(second)
            page.hover_pizza(second)
            btn2 = page.get_add_to_cart_button(second)
            page.click_add_to_cart(btn2)

        with allure.step("Проверить итоговую сумму"):
            expected = total_before + first_price + second_price
            WebDriverWait(set_up_browser, 15).until(
                lambda d: abs(page.get_cart_total() - expected) < 0.01
            )

    # TC-08
    @allure.story("TC-08 Повторное добавление одной пиццы невозможно")
    def test_add_same_pizza_twice(self, set_up_browser):
        page = MainPageActions(set_up_browser)

        with allure.step("Открыть главную страницу"):
            page.open_main_page()

        with allure.step("Добавить первую пиццу"):
            total_before = page.get_cart_total()
            pizza = page.get_first_pizza()
            price = page.get_pizza_price(pizza)
            page.hover_pizza(pizza)
            btn = page.get_add_to_cart_button(pizza)
            page.click_add_to_cart(btn)
            WebDriverWait(set_up_browser, 15).until(
                lambda d: abs(page.get_cart_total() - (total_before + price)) < 0.01
            )

        with allure.step("Дождаться появления кнопки 'Подробнее'"):
            WebDriverWait(set_up_browser, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "a.added_to_cart")
                )
            )

        with allure.step("Проверить, что видимой 'В корзину' больше нет"):
            add_buttons = pizza.find_elements(
                By.CSS_SELECTOR, "a.add_to_cart_button"
            )
            visible = [b for b in add_buttons if b.is_displayed()]
            assert not visible, "Кнопка 'В корзину' осталась видимой"

        with allure.step("Проверить, что в корзине 1 позиция"):
            page.open_cart()
            rows = set_up_browser.find_elements(
                By.CSS_SELECTOR, ".woocommerce-cart-form__cart-item"
            )
            assert len(rows) == 1
            qty = int(
                rows[0].find_element(By.CSS_SELECTOR, "input.qty")
                .get_attribute("value")
            )
            assert qty == 1