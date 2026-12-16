import requests
import json
from config import connect_timeout, read_timeout
from config import delay 
import time
max_retries = 3
try:
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3",
        "Accept": "application/json"
    })
    time.sleep(delay)
    response = session.get(
    "https://dummyjson.com/products",
    timeout=(connect_timeout, read_timeout)
    )
    response.raise_for_status() 
    data = response.json()
    products = data["products"]

    with open("products.json", "w", encoding="utf-8") as file:
        json.dump(products, file, indent=4, ensure_ascii=False)
    print(f"Total products: {len(products)}")
except requests.exceptions.Timeout:
    print("Request timed out.")
except requests.exceptions.RequestException:
    print("An error occurred during the request.")

