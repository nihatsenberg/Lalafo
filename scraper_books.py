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
def parse_card(card, page_url):
    link = card.select_one("h3 a")
    if link is None:
        raise ValueError("Title is missing")
    title = link["title"].strip()

    product_url = urljoin(page_url, link["href"])

    
    match = re.search(r"_(\d+)/index\.html", product_url)
    if match is None:
        raise ValueError("Key not found")
    key = "BK-" + match.group(1)

    
    price_tag = card.select_one("p.price_color")
    if price_tag is None:
        raise ValueError(f"{key}: price is missing")
    price = clean_price(price_tag.text)

    
    rating_tag = card.select_one("p.star-rating")
    if rating_tag is None or rating_tag["class"][1] not in RATINGS:
        raise ValueError(f"{key}: bad rating")
    rating = RATINGS[rating_tag["class"][1]]

    
    stock_tag = card.select_one("p.availability")
    in_stock = stock_tag is not None and "In stock" in stock_tag.text

    
    image = card.select_one("img")
    image_url = urljoin(page_url, image["src"]) if image else ""

    return {
        "key": key,
        "source": "books",
        "title": title,
        "price": str(price),
        "currency": "GBP",
        "rating": rating,
        "in_stock": in_stock,
        "url": product_url,
        "image_url": image_url,
    }
