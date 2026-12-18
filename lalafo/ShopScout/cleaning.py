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
    

# 2. Reytinqi rəqəmə çevirmək
def clean_rating(rating):
    ratings = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }

    if rating is None:
        return None

    if isinstance(rating, (int, float)):
        value = int(rating)
        if 1 <= value <= 5:
            return value
        raise ValueError("Rating must be between 1 and 5")

    rating = str(rating).strip()

    # HTML class: star-rating Three
    for word, number in ratings.items():
        if word.lower() in rating.lower().split():
            return number

    try:
        value = int(rating)
        if 1 <= value <= 5:
            return value
    except ValueError:
        pass

    raise ValueError(f"Invalid rating: {rating}")
    

# 3. Stok sayını müəyyən etmək
def extract_stock(availability):
    if availability is None:
        return None

    if isinstance(availability, int):
        return max(0, availability)

    text = str(availability).strip()

    match = re.search(
        r"\((\d+)\s+available\)",
        text,
        re.IGNORECASE
    )

    if match:
        return int(match.group(1))

    if "out of stock" in text.lower():
        return 0

    return None
    

# 4. Stok vəziyyətini yoxlamaq
def check_stock(stock):
    if stock is None:
        return False

    return stock > 0


# 5. Qiyməti AZN-ə çevirmək
def to_azn(price, currency, rates):
    price = Decimal(str(clean_price(price)))
    currency = str(currency).upper()

    rate = rates.get(currency)

    if rate is None:
        raise ValueError(
            f"Currency rate not found: {currency}"
        )

    rate = Decimal(str(rate))

    if rate <= 0:
        raise ValueError("Currency rate must be positive")

    result = price * rate

    return result.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


