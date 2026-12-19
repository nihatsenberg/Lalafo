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



def scrape_catalogue(page_limit=None):
    products = storage.load_json(PRODUCTS_FILE, {})
    url = START_URL
    pages_done = 0

    while url is not None:
        if page_limit is not None and pages_done >= page_limit:
            break

        html = get_page(url)
        if html is None:
            print("Stopped. Data collected so far is kept.")
            break

        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select("article.product_pod")
        skipped = 0

        for card in cards:
            try:
                book = parse_card(card, url)
            except ValueError as error:
                print(f"Skipped: {error}")
                skipped += 1
                continue

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if book["key"] in products:                  
                old = products[book["key"]]
                if old["price"] != book["price"]:
                    old["last_changed"] = now
                old.update(book)
                old["last_seen"] = now
            else:                                        
                book["first_seen"] = now
                book["last_seen"] = now
                book["last_changed"] = now
                products[book["key"]] = book

        
        if cards and skipped > len(cards) / 2:
            print("Page structure may have changed. Check the selectors.")
            break

        pages_done += 1
        print(f"[{pages_done}] {len(cards) - skipped} books")
        storage.save_json(PRODUCTS_FILE, products)       
        next_link = soup.select_one("li.next > a")
        if next_link is None:
            url = None
        else:
            url = urljoin(url, next_link["href"])

    print(f"Finished: {pages_done} pages, {len(products)} books in total")



def scrape_details(key):
    products = storage.load_json(PRODUCTS_FILE, {})
    if key not in products:
        print(f"{key} not found. Scrape the catalogue first.")
        return

    html = get_page(products[key]["url"])
    if html is None:
        return
    soup = BeautifulSoup(html, "html.parser")

    table = {}
    for row in soup.select("table.table-striped tr"):
        table[row.th.text.strip()] = row.td.text.strip()

    
    stock = 0
    match = re.search(r"\((\d+) available\)", table.get("Availability", ""))
    if match:
        stock = int(match.group(1))

    
    crumbs = soup.select("ul.breadcrumb li")
    category = crumbs[2].text.strip() if len(crumbs) > 2 else ""

    
    description = ""
    box = soup.select_one("div#product_description")
    if box and box.find_next_sibling("p"):
        description = box.find_next_sibling("p").text.strip()

    book = products[key]
    book["upc"] = table.get("UPC", "")
    book["category"] = category
    book["stock"] = stock
    book["reviews"] = int(table.get("Number of reviews", 0))
    book["description"] = description

    storage.save_json(PRODUCTS_FILE, products)
    print(f"Saved details for {key}")



if __name__ == "__main__":
    while True:
        print("\n1. Scrape catalogue\n2. Scrape details of one book\n0. Exit")
        choice = input("Select: ").strip()

        if choice == "1":
            text = input("How many pages? (Enter = all): ").strip()
            if text == "":
                scrape_catalogue()
            elif text.isdigit() and int(text) > 0:
                scrape_catalogue(int(text))
            else:
                print("Please enter a positive number.")
        elif choice == "2":
            scrape_details(input("Book key (e.g. BK-1000): ").strip().upper())
        elif choice == "0":
            break
        else:
            print("Please enter 0, 1 or 2.")
