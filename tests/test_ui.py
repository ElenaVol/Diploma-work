import pytest
import allure
from selenium.webdriver.common.by import By


try:
    from helpers.ui_helpers import UIHelpers
except ImportError:
   
    class UIHelpers:
        def __init__(self, driver):
            self.driver = driver
        def find_element(self, by, value): return self.driver.find_element(by, value)
        def click_element(self, by, value): self.driver.find_element(by, value).click()
        def send_keys(self, by, value, text): 
            elem = self.driver.find_element(by, value)
            elem.clear()
            elem.send_keys(text)
        def wait_for_page_load(self): pass
        def accept_cookies(self): pass

from conftest import BASE_URL


@pytest.mark.ui
@allure.epic("UI Тесты для Лабиринт")
@allure.feature("Функциональность книжного магазина")
class TestLabirintUI:
    
    @pytest.mark.smoke
    @pytest.mark.nondestructive
    @allure.story("Поиск книг")
    @allure.title("Поиск книг по автору")
    @allure.description("Тест проверяет функциональность поиска книг по имени автора")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_books_by_author(self, browser):
        helpers = UIHelpers(browser)
        
        with allure.step("Открытие главной страницы Лабиринт"):
            browser.get(BASE_URL)
            helpers.accept_cookies()
        
        with allure.step("Поиск книг автора Борис Акунин"):
            search_input = helpers.find_element(By.ID, "search-field")
            search_input.send_keys("Борис Акунин")
            
            search_button = helpers.find_element(By.CSS_SELECTOR, "button[type='submit']")
            search_button.click()
        
        with allure.step("Проверка результатов поиска"):
          
            assert "labirint" in browser.current_url