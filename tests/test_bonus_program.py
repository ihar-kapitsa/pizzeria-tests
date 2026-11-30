import allure

from actions.bonus_actions import BonusActions


@allure.feature("Бонусная программа")
class TestBonusProgram:

    @allure.story("Успешное оформление бонусной карты")
    def test_bonus_program_registration(self, set_up_browser):
        bonus = BonusActions(set_up_browser)

        with allure.step("Открыть страницу бонусной программы"):
            bonus.open_bonus_page()

        with allure.step("Заполнить имя и телефон"):
            bonus.fill_name("Иван")
            bonus.fill_phone("+79991234567")

        with allure.step("Нажать 'Оформить карту'"):
            bonus.click_submit()

        with allure.step("Принять alert"):
            bonus.accept_alert()

        with allure.step("Дождаться сообщения об успехе"):
            success = bonus.wait_success()
            assert "карта оформлена" in success.text.lower()

    @allure.story("Валидация пустых полей")
    def test_bonus_form_validation_empty_fields(self, set_up_browser):
        bonus = BonusActions(set_up_browser)

        with allure.step("Открыть страницу бонусной программы"):
            bonus.open_bonus_page()

        with allure.step("Нажать 'Оформить карту' с пустыми полями"):
            bonus.click_submit()

        with allure.step("Проверить сообщения об обязательности полей"):
            error_text = bonus.get_content_message().lower()
            assert "обязательно" in error_text
            assert "имя" in error_text
            assert "телефон" in error_text

    @allure.story("Валидация формата телефона")
    def test_bonus_form_validation_invalid_phone(self, set_up_browser):
        bonus = BonusActions(set_up_browser)

        with allure.step("Открыть страницу бонусной программы"):
            bonus.open_bonus_page()

        with allure.step("Заполнить имя и некорректный телефон"):
            bonus.fill_name("Иван")
            bonus.fill_phone("abc123")

        with allure.step("Нажать 'Оформить карту'"):
            bonus.click_submit()

        with allure.step("Проверить сообщение о неверном формате"):
            error_text = bonus.get_content_message().lower()
            assert "неверный формат" in error_text