import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Константы вместо фикстур
BASE_URL = "https://www.labirint.ru"
API_BASE_URL = "https://www.labirint.ru"


@pytest.fixture
def browser():
    """Фикстура для создания и закрытия браузера Chrome"""
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--headless")  # Всегда headless для стабильности
    
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    
    driver.implicitly_wait(10)
    
    yield driver
    
    driver.quit()