import csv
import json
import os
from datetime import datetime

# Məhsulların sütun ardıcıllığı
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


def create_export_folder():
    """Exports qovluğu yoxdursa yaradır."""
    os.makedirs("exports", exist_ok=True)


def create_filename(extension):
    """Unikal tarixli fayl adı yaradır."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    return os.path.join(
        "exports",
        f"products_{timestamp}.{extension}"
    )
    

def to_csv(products):
    """Məhsulları CSV formatında saxlayır."""
    create_export_folder()
    filename = create_filename("csv")

    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=PRODUCT_FIELDS,
            extrasaction="ignore"
        )

        writer.writeheader()

        for product in products:
            writer.writerow({
                field: product.get(field, "")
                for field in PRODUCT_FIELDS
            })

    print(f"CSV export completed: {filename}")
    return filename


def to_json(products):
    """Məhsulları JSON formatında saxlayır."""
    create_export_folder()
    filename = create_filename("json")

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(
            products,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"JSON export completed: {filename}")
    return filename


def to_report(products):
    """Kateqoriyalar üzrə TXT hesabatı yaradır."""
    create_export_folder()
    filename = create_filename("txt")

    categories = {}

    for product in products:
        category = product.get("category", "Uncategorized")

        if category not in categories:
            categories[category] = []

        categories[category].append(product)

    with open(filename, "w", encoding="utf-8") as file:
        file.write("SHOPSCOUT CATEGORY REPORT\n")
        file.write("=" * 40 + "\n\n")

        for category, items in sorted(categories.items()):
            file.write(f"Category: {category}\n")
            file.write(f"Product count: {len(items)}\n")

            prices = [
                float(item["price_azn"])
                for item in items
                if item.get("price_azn") not in (None, "")
            ]

            if prices:
                file.write(f"Minimum price (AZN): {min(prices):.2f}\n")
                file.write(f"Maximum price (AZN): {max(prices):.2f}\n")
                file.write(
                    f"Average price (AZN): {sum(prices) / len(prices):.2f}\n"
                )

            file.write("-" * 40 + "\n")

    print(f"TXT report completed: {filename}")
    return filename

