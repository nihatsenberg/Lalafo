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

try:
    clean_id = int(str(raw_id).strip())
except (ValueError, TypeError):
    clean_id = None

if clean_id is None:
    product_id = None
elif source == "books":
    product_id = f"BK-{clean_id}"
elif source == "dummyjson":
    product_id = f"API-{clean_id}"
else:
    product_id = f"SD-{clean_id}"
print(product_id)
