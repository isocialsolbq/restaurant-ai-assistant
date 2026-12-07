
from services.google_sheets import get_menu_data


# Tool 1: Retrieve the complete menu
def get_menu():

    menu = get_menu_data()

    return {
        "success": True,
        "total_items": len(menu),
        "menu": menu
    }


# Tool 2: Search for food items
def search_food_item(food_name):

    menu = get_menu_data()

    food_name = food_name.strip().lower()

    results = []

    for item in menu:

        if food_name and food_name in item["item_name"].lower():

            results.append(item)

    if results:

        return {
            "success": True,
            "items": results
        }

    return {
        "success": False,
        "message": "Food item not found."
    }


# Tool 3: Retrieve the price of a food item
def get_food_price(food_name):

    result = search_food_item(food_name)

    if not result["success"]:
        return result

    prices = []

    for item in result["items"]:

        prices.append({
            "item_id": item["item_id"],
            "item_name": item["item_name"],
            "price": item["price"],
            "currency": "PKR"
        })

    return {
        "success": True,
        "items": prices
    }
