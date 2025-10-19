import allure
import requests
import json


class ApiHelpers:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json"
        })
    
    def get(self, endpoint, params=None):
        url = f"{self.base_url}{endpoint}"
        return self.session.get(url, params=params)
    
    def post(self, endpoint, data=None):
        url = f"{self.base_url}{endpoint}"
        return self.session.post(url, json=data)
    
    def add_to_cart(self, product_id):
        endpoint = "/cart/put"
        data = {"product_id": product_id}
        return self.post(endpoint, data)
    
    def get_cart(self):
        endpoint = "/cart"
        return self.get(endpoint)
    
    def clear_cart(self):
        endpoint = "/cart/clear"
        return self.session.delete(f"{self.base_url}{endpoint}")
    
    def assert_status_code(self, response, expected_status):
        assert response.status_code == expected_status, \
            f"Ожидался статус {expected_status}, получен {response.status_code}"
        return response
    
    def assert_response_contains(self, response, expected_text):
        assert expected_text in response.text, \
            f"Текст '{expected_text}' не найден в ответе"
        return response