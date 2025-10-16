import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class UIHelpers:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
    
    @allure.step("Поиск элемента: {by} = {value}")
    def find_element(self, by, value):
        return self.wait.until(EC.presence_of_element_located((by, value)))
    
    @allure.step("Клик по элементу: {by} = {value}")
    def click_element(self, by, value):
        element = self.wait.until(EC.element_to_be_clickable((by, value)))
        element.click()
    
    @allure.step("Ввод текста '{text}' в элемент: {by} = {value}")
    def send_keys(self, by, value, text):
        element = self.find_element(by, value)
        element.clear()
        element.send_keys(text)
    
    @allure.step("Ожидание загрузки страницы")
    def wait_for_page_load(self):
        self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
    
    @allure.step("Принятие cookie-уведомления")
    def accept_cookies(self):
        try:
            cookie_button = self.wait.until(
                EC.element_to_be_clickable((By.CLASS_NAME, "cookie-policy__button"))
            )
            cookie_button.click()
        except TimeoutException:
            pass
    
    @allure.step("Скриншот текущей страницы")
    def take_screenshot(self, name="screenshot"):
        allure.attach(
            self.driver.get_screenshot_as_png(),
            name=name,
            attachment_type=allure.attachment_type.PNG
        )