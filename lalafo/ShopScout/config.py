import json
config = {}
try:
    with open("config.json", "r") as file:
        config = json.load(file)

except FileNotFoundError:
    print("config.json file not found!")

except json.JSONDecodeError:
    print("Invalid JSON format!")

delay = config.get("delay", 2)
connect_timeout = config.get("connect_timeout", 10)
read_timeout = config.get("read_timeout", 10)
page_limit = config.get("page_limit", 5)
enable_cache = config.get("cache_enabled", True)

print(f"Delay: {delay}")
print(f"Connect Timeout: {connect_timeout}")
print(f"Read Timeout: {read_timeout}")
print(f"Page Limit: {page_limit}")
print(f"Cache Enabled: {enable_cache}")