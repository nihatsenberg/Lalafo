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
    

# 6. API endiriminin faizini hesablamaq
def calculate_discount(price, original_price):
    price = Decimal(str(clean_price(price)))
    original_price = Decimal(str(clean_price(original_price)))

    if original_price <= 0:
        return None

    if price > original_price:
        return None

    discount = (
        (original_price - price)
        / original_price
    ) * 100

    return discount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# 7. Məhsul məlumatlarını vahid formata salmaq
def clean_product(raw, source, key, config, existing=None):

    try:
        if not isinstance(raw, dict):
            raise ValueError("Product data must be a dictionary")

        title = str(raw.get("title") or "").strip()

        if not title:
            raise ValueError("Product title is missing")

        currency = str(
            raw.get("currency") or
            ("GBP" if source == "books" else "USD")
        ).upper()

        price = clean_price(raw.get("price"))

        rates = config.get("currency_rates_to_azn", {})

        price_azn = to_azn(price, currency, rates)

        rating_value = raw.get("rating")

        rating = (
            clean_rating(rating_value)
            if rating_value not in (None, "")
            else None
        )

        stock_value = raw.get("stock")

        if stock_value is None:
            stock_value = raw.get("availability")

        stock = extract_stock(stock_value)

        if "in_stock" in raw:
            in_stock = bool(raw["in_stock"])
        elif stock is not None:
            in_stock = stock > 0
        else:
            in_stock = (
                "in stock" in str(raw.get("availability", "")).lower()
                and "out of stock" not in str(
                    raw.get("availability", "")
                ).lower()
            )

        # Tarix məlumatları
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        )

        if existing:
            first_seen = existing.get("first_seen", now)
            old_price = str(existing.get("price", ""))

            last_changed = (
                now if old_price != str(price)
                else existing.get("last_changed", now)
            )
        else:
            first_seen = now
            last_changed = now

        product = {
            "key": key,
            "source": source,
            "title": title,
            "category": str(
                raw.get("category") or "Uncategorized"
            ),
            "price": str(price),
            "currency": currency,
            "price_azn": str(price_azn),
            "rating": rating,
            "in_stock": in_stock,
            "stock": stock,
            "upc": str(raw.get("upc") or ""),
            "url": str(raw.get("url") or ""),
            "image_url": str(raw.get("image_url") or ""),
            "first_seen": first_seen,
            "last_seen": now,
            "last_changed": last_changed
        }

        return {
            field: product[field]
            for field in PRODUCT_FIELDS
        }

    except (ValueError, TypeError, InvalidOperation, KeyError) as error:

        logger.warning(
            "Rejected product %s: %s",
            key,
            error
        )

        print(f"[REJECTED] {key}: {error}")

        return None


