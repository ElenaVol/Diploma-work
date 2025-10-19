import pytest
import allure
import requests


try:
    from helpers.api_helpers import ApiHelpers
except ImportError:
 
    class ApiHelpers:
        def __init__(self, base_url):
            self.base_url = base_url
        def get(self, endpoint, params=None): 
            return requests.get(f"{self.base_url}{endpoint}", params=params)

from conftest import API_BASE_URL


@pytest.mark.api
@allure.epic("API Тесты для Лабиринт")
@allure.feature("API функциональность")
class TestLabirintAPI:
    
    @pytest.fixture
    def api_client(self):
        return ApiHelpers(API_BASE_URL)
    
    @pytest.mark.smoke
    @allure.story("Основная функциональность")
    @allure.title("Проверка доступности главной страницы")
    @allure.description("Тест проверяет что главная страница возвращает корректный ответ")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_main_page_status(self, api_client):
        with allure.step("Выполнение запроса к главной странице"):
            response = api_client.get("/")
        
        with allure.step("Проверка успешного ответа"):
            assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"