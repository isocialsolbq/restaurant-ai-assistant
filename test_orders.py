
import json

from tools.order_tools import (
    calculate_order_total,
    place_order,
    get_order_details
)


def display_result(title, result):

    print("\n" + "=" * 45)
    print(title)
    print("=" * 45)

    print(json.dumps(result, indent=4))


# Sample customer order
items = [
    {
        "item_id": "F001",
        "quantity": 3
    },
    {
        "item_id": "F007",
        "quantity": 2
    }
]


# Test 1: Calculate order total
order = calculate_order_total(items)

display_result(
    "TEST 1: ORDER CALCULATION",
    order
)


# Test 2: Insufficient stock
display_result(
    "TEST 2: INSUFFICIENT STOCK",
    calculate_order_total([
        {
            "item_id": "F001",
            "quantity": 10000
        }
    ])
)


# Test 3: Invalid quantity
display_result(
    "TEST 3: INVALID QUANTITY",
    calculate_order_total([
        {
            "item_id": "F001",
            "quantity": -3
        }
    ])
)


# Test 4: Place a real test order
if order["success"]:

    confirmation = input(
        "\nPlace test order? (yes/no): "
    )

    if confirmation.strip().lower() == "yes":

        result = place_order(
            customer_name="Test Customer",
            customer_phone="03000000000",
            items=items,
            confirmed_total=order["grand_total"]
        )

        display_result(
            "TEST 4: PLACE ORDER",
            result
        )

        # Test 5: Retrieve saved order
        if result["success"]:

            details = get_order_details(
                result["order_id"],
                "03000000000"
            )

            display_result(
                "TEST 5: ORDER DETAILS",
                details
            )

    else:

        print("Order placement skipped.")
