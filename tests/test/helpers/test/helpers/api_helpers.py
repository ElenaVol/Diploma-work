import allure
import requests
import json


class ApiHelpers:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
            "Content-Type": "application/json"
        })
    
    @allure.step("GET запрос к {endpoint}")
    def get(self, endpoint, params=None):
        url = f"{self.base_url}{endpoint}"
        with allure.step(f"Выполнение GET запроса: {url}"):
            response = self.session.get(url, params=params)
            self._attach_response_details(response)
            return response
    
    @allure.step("POST запрос к {endpoint}")
    def post(self, endpoint, data=None):
        url = f"{self.base_url}{endpoint}"
        with allure.step(f"Выполнение POST запроса: {url}"):
            response = self.session.post(url, json=data)
            self._attach_response_details(response)
            return response
    
    @allure.step("Добавление товара {product_id} в корзину")
    def add_to_cart(self, product_id):
        endpoint = "/cart/put"
        data = {"product_id": product_id}
        return self.post(endpoint, data)
    
    def _attach_response_details(self, response):
        """Прикрепление деталей ответа к Allure отчету"""
        allure.attach(
            f"URL: {response.url}\nStatus Code: {response.status_code}\nHeaders: {dict(response.headers)}",
            name="Response Details",
            attachment_type=allure.attachment_type.TEXT
        )
        
        if response.text:
            try:
               
                json_response = json.dumps(response.json(), indent=2, ensure_ascii=False)
                allure.attach(
                    json_response,
                    name="Response Body",
                    attachment_type=allure.attachment_type.JSON
                )
            except:
               
                allure.attach(
                    response.text,
                    name="Response Body",
                    attachment_type=allure.attachment_type.TEXT
                )