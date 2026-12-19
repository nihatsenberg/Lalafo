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

