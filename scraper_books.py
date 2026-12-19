import re
import time
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from ShopScout import storage
from ShopScout.cleaning import clean_price   
START_URL = "https://books.toscrape.com/catalogue/page-1.html"
DELAY = 1.0
PRODUCTS_FILE = "data/products.json"
HEADERS = {"User-Agent": "ShopScout/1.0 (577E student project; team02@example.com)"}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

session = requests.Session()



def get_page(url):
    for attempt in range(1, 5):                      
        time.sleep(DELAY)                            

        try:
            response = session.get(url, headers=HEADERS, timeout=(5, 15))
        except requests.exceptions.RequestException:
            print(f"Attempt {attempt} failed: no connection")
        else:
            if response.status_code == 200:
                response.encoding = "utf-8"         
                return response.text
            if response.status_code in (400, 401, 403, 404):
                print(f"HTTP {response.status_code}: {url}")
                return None                          
            print(f"Attempt {attempt} failed: HTTP {response.status_code}")

        time.sleep(2 ** (attempt - 1))              
    print(f"Giving up: {url}")
    return None
