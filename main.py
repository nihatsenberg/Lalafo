import time
import json

while True:
        print(36*"=")
        print("SHOPSCOUT - E-COMMERCE DATA COLLECTOR")
        print(36*"=")
        print("Books: 1000 (last scrape 2026-12-05 14:20)\nAPI products: 0 (not downloaded yet)\nAPI login: not logged")
        choice = input("\n 1. Scrape book catalogue (listing pages)\n 2. Scrape book details (selected books)\n 3. Download products from the API\n 4. API login / my profile / logout\n 5. Search, filter and sort products\n 6. Product details and price history\n 7. Price and stock change report\n 8. Statistics and category report\n 9. Export data (CSV / JSON)\n 10. Settings (delay, timeouts, page limit, cache)\n 11. Request log and cache status\n 0. Exit\nSelect an option:")
        match choice:
            case "0":
                print('Goodbye!')
                break
            case "1":
                print('Scraping book catalogue...')
                time.sleep(2)
            case "2":
                print('Scraping book details...')
                time.sleep(2)
            case "3":
                print('Downloading products from the API...')
                time.sleep(2)
            case "4":
                print('API login / my profile / logout...')
                time.sleep(2)
            case "5":
                print('Searching, filtering and sorting products...')
                time.sleep(2)
            case "6":
                print('Viewing product details and price history...')
                time.sleep(2)
            case "7":
                print('Generating price and stock change report...')
                time.sleep(2)
            case "8":
                print('Generating statistics and category report...')
                time.sleep(2)
            case "9":
                print('Exporting data (CSV / JSON)...')
                time.sleep(2)
            case "10":
                print('Opening settings (delay, timeouts, page limit, cache)...')   
                time.sleep(2)
            case "11":
                print('Viewing request log and cache status...')
                time.sleep(2)
            case _:
                print('Invalid option. Please try again.')
                time.sleep(1)
                continue