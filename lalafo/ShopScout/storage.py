import json
import os
from datetime import datetime



def save_json(path, data):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)  

    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)
    except OSError as error:
        print(f"Cannot write {path}: {error}. Previous file kept.")
def load_json(path, default):

    if not os.path.exists(path):
        save_json(path, default)
        return default

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        broken_path = f"{path}.broken-{stamp}"
        os.replace(path, broken_path)
        print(f"WARNING: {path} is corrupted. Saved as {broken_path}. Starting empty.")
        save_json(path, default)
        return default
    except OSError as error:
        print(f"Cannot read {path}: {error}")
        return default
