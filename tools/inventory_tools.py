
from services.google_sheets import (
    get_menu_data,
    get_inventory_data
)


# Tool 4: Check food availability
def check_availability(item_id, quantity=1):

    # Validate requested quantity
    if type(quantity) is not int or quantity <= 0:

        return {
            "success": False,
            "message": "Quantity must be a positive integer."
        }

    inventory = get_inventory_data()

    item_id = item_id.strip().upper()

    for item in inventory:

        if item["item_id"] == item_id:

            available = int(item["available_quantity"])

            return {
                "success": True,
                "item_id": item_id,
                "item_name": item["item_name"],
                "requested_quantity": quantity,
                "available_quantity": available,
                "is_available": available >= quantity
            }

    return {
        "success": False,
        "message": "Food item not found in inventory."
    }


# Tool 5: Retrieve all available food items
def get_available_foods():

    menu = get_menu_data()

    inventory = get_inventory_data()

    available_foods = []

    for food in menu:

        for stock in inventory:

            if food["item_id"] == stock["item_id"]:

                quantity = int(stock["available_quantity"])

                if quantity > 0:

                    available_foods.append({
                        "item_id": food["item_id"],
                        "item_name": food["item_name"],
                        "category": food["category"],
                        "price": food["price"],
                        "available_quantity": quantity
                    })

                break

    return {
        "success": True,
        "total_items": len(available_foods),
        "items": available_foods
    }
