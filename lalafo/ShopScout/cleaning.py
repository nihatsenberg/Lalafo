from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

raw_price = "Â£51.77"
cleaned = raw_price.replace("Â", "").replace("£", "").replace(",", "").strip()

try:
    if cleaned == "":
        price_decimal = None
    else:
        price_decimal = Decimal(cleaned).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
except InvalidOperation:
    price_decimal = None

print(price_decimal)
source = "books"
source = str(source).strip().lower()
raw_id=1
