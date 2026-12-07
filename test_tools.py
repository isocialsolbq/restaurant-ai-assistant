
import json

from tools.menu_tools import (
    get_menu,
    search_food_item,
    get_food_price
)

from tools.inventory_tools import (
    check_availability,
    get_available_foods
)


# Helper function to display results
def display_result(title, result):

    print("\n" + "=" * 45)
    print(title)
    print("=" * 45)

    print(json.dumps(result, indent=4))


# Test 1: Complete menu
display_result(
    "TEST 1: COMPLETE MENU",
    get_menu()
)


# Test 2: Search food
display_result(
    "TEST 2: SEARCH FOOD",
    search_food_item("Chicken")
)


# Test 3: Food price
display_result(
    "TEST 3: FOOD PRICE",
    get_food_price("Zinger Burger")
)


# Test 4: Available quantity
display_result(
    "TEST 4: CHECK AVAILABILITY",
    check_availability("F001", 5)
)


# Test 5: Insufficient stock
display_result(
    "TEST 5: INSUFFICIENT STOCK",
    check_availability("F001", 100)
)


# Test 6: Available foods
display_result(
    "TEST 6: AVAILABLE FOODS",
    get_available_foods()
)


# Test 7: Food not found
display_result(
    "TEST 7: FOOD NOT FOUND",
    search_food_item("Chocolate Cake")
)


# Test 8: Invalid quantity
display_result(
    "TEST 8: INVALID QUANTITY",
    check_availability("F001", -5)
)
