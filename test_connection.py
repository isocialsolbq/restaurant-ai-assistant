
from services.google_sheets import (
    connect_google_sheets,
    get_menu_data,
    get_inventory_data,
    get_orders_data
)

try:

    # Test spreadsheet connection
    spreadsheet = connect_google_sheets()

    print("Connection successful!")
    print("Spreadsheet:", spreadsheet.title)

    # Retrieve menu
    print("\n========== MENU ==========")

    menu = get_menu_data()

    for item in menu:
        print(
            item["item_name"],
            "- Rs.",
            item["price"]
        )

    # Retrieve inventory
    print("\n========== INVENTORY ==========")

    inventory = get_inventory_data()

    for item in inventory:
        print(
            item["item_name"],
            "- Available:",
            item["available_quantity"]
        )

    # Retrieve orders
    print("\n========== ORDERS ==========")

    orders = get_orders_data()

    if orders:
        for order in orders:
            print(order)
    else:
        print("No orders found.")

except Exception as error:

    print("An error occurred:")
    print(error)
