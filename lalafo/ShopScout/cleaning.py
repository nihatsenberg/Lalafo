import re
import logging
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

logger = logging.getLogger(__name__)

# Məhsul məlumatlarının standart sahələri
PRODUCT_FIELDS = [
    "key",
    "source",
    "title",
    "category",
    "price",
    "currency",
    "price_azn",
    "rating",
    "in_stock",
    "stock",
    "upc",
    "url",
    "image_url",
    "first_seen",
    "last_seen",
    "last_changed"
]


# 1. Qiyməti təmizləmək
def clean_price(price):
    if price is None:
        raise ValueError("Price is missing")

    price = str(price).strip()

    # Səhv kodlaşdırılmış valyuta işarəsini düzəltmək
    price = price.replace("Â£", "£")
    price = price.replace("£", "")
    price = price.replace("$", "")
    price = price.replace("€", "")
    price = price.replace(",", "").strip()

    match = re.search(r"\d+(?:\.\d+)?", price)

    if not match:
        raise ValueError(f"Invalid price: {price}")

    try:
        amount = Decimal(match.group())
    except InvalidOperation:
        raise ValueError("Price must be numeric")

    if amount < 0:
        raise ValueError("Price cannot be negative")

    return amount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

