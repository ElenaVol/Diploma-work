import pytest
import allure
import sys
import os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class UIHelpers:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
    
    def find_element(self, by, value):
        return self.wait.until(EC.presence_of_element_located((by, value)))
    
    def click_element(self, by, value):
        element = self.wait.until(EC.element_to_be_clickable((by, value)))
        element.click()
    
    def send_keys(self, by, value, text):
        element = self.find_element(by, value)
        element.clear()
        element.send_keys(text)
    
    def wait_for_page_load(self):
        self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
    
    def accept_cookies(self):
        try:
            cookie_button = self.wait.until(
                EC.element_to_be_clickable((By.CLASS_NAME, "cookie-policy__button"))
            )
            cookie_button.click()
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name="after_accept_cookies",
                attachment_type=allure.attachment_type.PNG
            )
        except TimeoutException:
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name="no_cookie_notification",
                attachment_type=allure.attachment_type.PNG
            )
    
    def take_screenshot(self, name="screenshot"):
        allure.attach(
            self.driver.get_screenshot_as_png(),
            name=name,
            attachment_type=allure.attachment_type.PNG
        )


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
    def test_search_books_by_author(self, browser, base_url):
        with allure.step("Открытие главной страницы Лабиринт"):
            helpers = UIHelpers(browser)
            browser.get(base_url)
            helpers.accept_cookies()
            helpers.take_screenshot("main_page")
        
        with allure.step("Поиск книг автора Борис Акунин"):
            search_input = helpers.find_element(By.ID, "search-field")
            search_input.send_keys("Борис Акунин")
            
            search_button = helpers.find_element(By.CSS_SELECTOR, "button[type='submit']")
            search_button.click()
            
            helpers.wait_for_page_load()
            helpers.take_screenshot("search_results")
        
        with allure.step("Проверка результатов поиска"):
            results = helpers.find_element(By.CLASS_NAME, "products-row")
            assert results is not None, "Результаты поиска не отображаются"
            
            author_elements = browser.find_elements(By.CSS_SELECTOR, ".product .product-author a")
            assert len(author_elements) > 0, "Не найдены книги автора"
            
            author_names = [elem.text for elem in author_elements]
            assert any("Акунин" in name for name in author_names), f"Автор Акунин не найден в результатах: {author_names}"
            
            allure.attach(
                f"Найдено авторов: {len(author_elements)}\nСписок авторов: {author_names}",
                name="Search Results Info",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @pytest.mark.smoke
    @pytest.mark.nondestructive
    @allure.story("Навигация по жанрам")
    @allure.title("Поиск книг по жанру")
    @allure.description("Тест проверяет переход к книгам определенного жанра через навигацию")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_books_by_genre(self, browser, base_url):
        with allure.step("Открытие главной страницы"):
            helpers = UIHelpers(browser)
            browser.get(base_url)
            helpers.accept_cookies()
        
        with allure.step("Переход в раздел фантастики"):
            genre_link = helpers.find_element(By.CSS_SELECTOR, "a[href*='fantastika']")
            genre_link.click()
            
            helpers.wait_for_page_load()
            helpers.take_screenshot("genre_page")
        
        with allure.step("Проверка страницы жанра"):
            page_title = helpers.find_element(By.CSS_SELECTOR, "h1")
            assert "фантастика" in page_title.text.lower(), f"Заголовок страницы не соответствует жанру: {page_title.text}"
            
            books = browser.find_elements(By.CLASS_NAME, "product")
            assert len(books) > 0, "На странице жанра не найдено книг"
            
            allure.attach(
                f"Заголовок страницы: {page_title.text}\nНайдено книг: {len(books)}",
                name="Genre Page Info",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @pytest.mark.nondestructive
    @allure.story("Фильтрация")
    @allure.title("Фильтрация книг по жанру")
    @allure.description("Тест проверяет работу фильтров по жанру в результатах поиска")
    @allure.severity(allure.severity_level.NORMAL)
    def test_filter_books_by_genre(self, browser, base_url):
        with allure.step("Открытие страницы поиска"):
            helpers = UIHelpers(browser)
            browser.get(f"{base_url}/search/")
            helpers.accept_cookies()
        
        with allure.step("Выполнение поиска по запросу 'роман'"):
            search_input = helpers.find_element(By.ID, "search-field")
            search_input.send_keys("роман")
            
            search_button = helpers.find_element(By.CSS_SELECTOR, "button[type='submit']")
            search_button.click()
            
            helpers.wait_for_page_load()
            helpers.take_screenshot("before_filter")
        
        with allure.step("Применение фильтра по жанру 'Детективы'"):
            detective_filter = helpers.find_element(By.CSS_SELECTOR, "input[value*='detektivy']")
            browser.execute_script("arguments[0].click();", detective_filter)
            
            helpers.wait_for_page_load()
            helpers.take_screenshot("after_filter")
        
        with allure.step("Проверка применения фильтра"):
            active_filters = helpers.find_element(By.CLASS_NAME, "filters-selected")
            assert "детектив" in active_filters.text.lower(), f"Фильтр 'детектив' не применен: {active_filters.text}"
            
            allure.attach(
                f"Активные фильтры: {active_filters.text}",
                name="Active Filters",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @pytest.mark.nondestructive
    @allure.story("Фильтрация")
    @allure.title("Фильтрация книг по наличию")
    @allure.description("Тест проверяет фильтрацию книг по наличию в магазине")
    @allure.severity(allure.severity_level.NORMAL)
    def test_filter_books_by_availability(self, browser, base_url):
        with allure.step("Открытие страницы с книгами"):
            helpers = UIHelpers(browser)
            browser.get(f"{base_url}/books/")
            helpers.accept_cookies()
            helpers.take_screenshot("books_page_before_filter")
        
        with allure.step("Применение фильтра 'В наличии'"):
            available_filter = helpers.find_element(By.CSS_SELECTOR, "input[value*='available']")
            browser.execute_script("arguments[0].click();", available_filter)
            
            helpers.wait_for_page_load()
            helpers.take_screenshot("books_page_after_filter")
        
        with allure.step("Проверка отфильтрованных результатов"):
            buy_buttons = browser.find_elements(By.CSS_SELECTOR, ".btn-buy")
            assert len(buy_buttons) > 0, "Не найдено книг в наличии"
            
            for i, button in enumerate(buy_buttons[:3]):
                button_class = button.get_attribute("class")
                assert "btn-primary" in button_class, f"Кнопка {i+1} не активна: {button_class}"
            
            allure.attach(
                f"Найдено книг в наличии: {len(buy_buttons)}",
                name="Available Books Count",
                attachment_type=allure.attachment_type.TXT
            )
    
    @pytest.mark.smoke
    @pytest.mark.nondestructive
    @allure.story("Корзина")
    @allure.title("Добавление книг в корзину")
    @allure.description("Тест проверяет процесс добавления книги в корзину")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_books_to_cart(self, browser, base_url):
        with allure.step("Открытие страницы с книгами"):
            helpers = UIHelpers(browser)
            browser.get(f"{base_url}/books/")
            helpers.accept_cookies()
        
        with allure.step("Добавление первой доступной книги в корзину"):
            buy_button = helpers.find_element(By.CSS_SELECTOR, ".btn-buy")
            book_title = helpers.find_element(By.CSS_SELECTOR, ".product-title a").text
            
            buy_button.click()
            helpers.take_screenshot("after_add_to_cart")
        
        with allure.step("Переход в корзину для проверки"):
            cart_link = helpers.find_element(By.CSS_SELECTOR, "a[data-toggle='dropdown']")
            cart_link.click()
            
            cart_content = helpers.find_element(By.CLASS_NAME, "basket-dropdown-block")
            assert book_title in cart_content.text, f"Книга '{book_title}' не найдена в корзине"
            
            cart_counter = helpers.find_element(By.CLASS_NAME, "basket-in-cart")
            cart_count = int(cart_counter.text)
            assert cart_count > 0, "Счетчик корзины не увеличился"
            
            allure.attach(
                f"Добавленная книга: {book_title}\nКоличество в корзине: {cart_count}",
                name="Cart Information",
                attachment_type=allure.attachment_type.TEXT
            )
      