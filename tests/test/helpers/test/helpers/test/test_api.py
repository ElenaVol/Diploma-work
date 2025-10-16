import pytest
import allure
import requests
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, root_dir)

from helpers.api_helpers import ApiHelpers


@pytest.mark.api
@allure.epic("API Тесты для Лабиринт")
@allure.feature("API функциональность")
class TestLabirintAPI:
    
    @pytest.fixture
    def api_client(self, api_base_url):
        return ApiHelpers(api_base_url)
    
    @pytest.mark.smoke
    @allure.story("Основная функциональность")
    @allure.title("Проверка доступности главной страницы")
    @allure.description("Тест проверяет что главная страница возвращает статус 200")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_main_page_status(self, api_client):
        with allure.step("Выполнение запроса к главной странице"):
            response = api_client.get("/")
        
        with allure.step("Проверка статуса и content-type"):
            assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
            assert "text/html" in response.headers.get("Content-Type", ""), "Неверный content-type"
            
            allure.attach(
                f"Status Code: {response.status_code}\nContent-Type: {response.headers.get('Content-Type')}",
                name="Response Headers",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @pytest.mark.smoke
    @allure.story("Корзина")
    @allure.title("Проверка доступности страницы корзины")
    @allure.description("Тест проверяет доступность страницы корзины")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_cart_page_status(self, api_client):
        with allure.step("Выполнение запроса к странице корзины"):
            response = api_client.get("/cart/")
        
        with allure.step("Проверка статуса ответа"):
            assert response.status_code in [200, 302], f"Неожиданный статус: {response.status_code}"
            
            allure.attach(
                f"Status Code: {response.status_code}\nLocation: {response.headers.get('Location', 'N/A')}",
                name="Cart Response Info",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @allure.story("Поиск")
    @allure.title("Позитивный тест API поиска")
    @allure.description("Тест проверяет успешный поиск через API")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_api_positive(self, api_client):
        with allure.step("Выполнение поискового запроса 'Гарри Поттер'"):
            response = api_client.get("/search/", params={"q": "Гарри Поттер"})
        
        with allure.step("Проверка успешного ответа"):
            assert response.status_code == 200, f"Поисковый запрос завершился с ошибкой: {response.status_code}"
            
            allure.attach(
                f"Search Query: Гарри Поттер\nStatus Code: {response.status_code}",
                name="Search API Info",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @allure.story("Негативные тесты")
    @allure.title("Пустой запрос к API")
    @allure.description("Тест проверяет обработку пустого запроса API")
    @allure.severity(allure.severity_level.NORMAL)
    def test_empty_request_negative(self, api_client):
        with allure.step("Отправка пустого POST запроса"):
            response = api_client.post("/api/endpoint", data={})
        
        with allure.step("Проверка ошибки клиента или сервера"):
            assert response.status_code >= 400, f"Ожидалась ошибка 4xx/5xx, получен: {response.status_code}"
            
            allure.attach(
                f"Expected: >= 400\nActual: {response.status_code}",
                name="Empty Request Result",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @allure.story("Негативные тесты")
    @allure.title("Поиск без токена авторизации")
    @allure.description("Тест проверяет поведение API при запросе без токена авторизации")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_without_token_negative(self, api_client):
        with allure.step("Создание сессии без заголовков авторизации"):
            session = requests.Session()
            
        with allure.step("Выполнение запроса поиска без токена"):
            response = session.get(f"{api_client.base_url}/api/search", params={"q": "test"})
        
        with allure.step("Проверка ответа"):
            assert response.status_code in [401, 403, 302, 200], f"Неожиданный статус: {response.status_code}"
            
            allure.attach(
                f"Status Code: {response.status_code}\nHeaders: {dict(response.headers)}",
                name="No Token Response",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @pytest.mark.smoke
    @allure.story("Корзина")
    @allure.title("Позитивный тест добавления в корзину")
    @allure.description("Тест проверяет успешное добавление товара в корзину через API")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_to_cart_positive(self, api_client):
        with allure.step("Подготовка тестовых данных"):
            test_product_id = "12345"
            
        with allure.step("Добавление товара в корзину"):
            response = api_client.add_to_cart(test_product_id)
        
        with allure.step("Проверка успешного добавления"):
            assert response.status_code in [200, 201, 302], f"Неожиданный статус при добавлении в корзину: {response.status_code}"
            
            allure.attach(
                f"Product ID: {test_product_id}\nStatus Code: {response.status_code}",
                name="Add to Cart Result",
                attachment_type=allure.attachment_type.TEXT
            )
    
    @allure.story("Негативные тесты")
    @allure.title("Запрос к несуществующему endpoint")
    @allure.description("Тест проверяет обработку запроса к несуществующему API endpoint")
    @allure.severity(allure.severity_level.MINOR)
    def test_invalid_endpoint_negative(self, api_client):
        with allure.step("Выполнение запроса к несуществующему endpoint"):
            response = api_client.get("/api/nonexistent-endpoint")
        
        with allure.step("Проверка ошибки 404"):
            assert response.status_code == 404, f"Ожидался статус 404, получен {response.status_code}"
            
            allure.attach(
                f"Expected: 404\nActual: {response.status_code}",
                name="Invalid Endpoint Result",
                attachment_type=allure.attachment_type.TEXT
            )