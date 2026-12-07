
import uuid

from datetime import datetime, timezone, timedelta
from threading import Lock
from decimal import Decimal
import re

from services.google_sheets import (
    connect_google_sheets,
    get_menu_data,
    get_inventory_data,
    get_orders_data
)

from config.settings import (
    INVENTORY_SHEET,
    ORDERS_SHEET
)

# Prevent simultaneous orders within this Python process
ORDER_LOCK = Lock()



def validate_customer_details(
    customer_name,
    customer_phone
):

    if not isinstance(customer_name, str):

        return {
            "success": False,
            "message": "Invalid customer name."
        }

    if not isinstance(customer_phone, str):

        return {
            "success": False,
            "message": "Invalid phone number."
        }

    customer_name = customer_name.strip()

    # Remove spaces and hyphens from phone number
    customer_phone = re.sub(
        r"[\s-]",
        "",
        customer_phone
    )

    # Validate customer name
    if len(customer_name) < 2 or len(customer_name) > 100:

        return {
            "success": False,
            "message": "Please enter a valid customer name."
        }

    if not any(char.isalpha() for char in customer_name):

        return {
            "success": False,
            "message": "Please enter a valid customer name."
        }

    # Convert international Pakistani format
    if customer_phone.startswith("+92"):

        customer_phone = "0" + customer_phone[3:]

    elif customer_phone.startswith("0092"):

        customer_phone = "0" + customer_phone[4:]

    # Validate Pakistani mobile number
    if not re.fullmatch(r"03[0-9]{9}", customer_phone):

        return {
            "success": False,
            "message": "Please enter a valid Pakistani mobile number."
        }

    return {
        "success": True,
        "customer_name": customer_name,
        "customer_phone": customer_phone
    }



# Generate a unique order ID
def generate_order_id():

    return "ORD-" + uuid.uuid4().hex.upper()



# Part 3


# Calculate order total
def calculate_order_total(items):

    if not isinstance(items, list) or not items:

        return {
            "success": False,
            "message": "Order must contain at least one item."
        }

    menu = get_menu_data()
    inventory = get_inventory_data()

    # Convert lists into dictionaries using item IDs
    menu_map = {
        item["item_id"]: item
        for item in menu
    }

    inventory_map = {
        item["item_id"]: item
        for item in inventory
    }

    # Combine duplicate food items
    requested_items = {}

    for item in items:

        if not isinstance(item, dict):
            return {
                "success": False,
                "message": "Invalid order item."
            }

        item_id = str(
            item.get("item_id", "")
        ).strip().upper()

        quantity = item.get("quantity")

        if type(quantity) is not int or quantity <= 0:

            return {
                "success": False,
                "message": "Quantity must be a positive integer."
            }

        requested_items[item_id] = (
            requested_items.get(item_id, 0) + quantity
        )

    order_items = []
    grand_total = Decimal("0")

    for item_id, quantity in requested_items.items():

        # Check whether food exists
        if item_id not in menu_map:

            return {
                "success": False,
                "message": f"Food item {item_id} not found."
            }

        # Check inventory record
        if item_id not in inventory_map:

            return {
                "success": False,
                "message": f"No inventory found for {item_id}."
            }

        food = menu_map[item_id]

        available = int(
            inventory_map[item_id]["available_quantity"]
        )

        # Validate available quantity
        if quantity > available:

            return {
                "success": False,
                "message": (
                    f"Only {available} servings of "
                    f"{food['item_name']} are available."
                )
            }

        # Calculate price
        unit_price = Decimal(str(food["price"]))

        if not unit_price.is_finite() or unit_price < 0:
            return {
                "success": False,
                "message": "Invalid food price in database."
            }

        total_price = unit_price * quantity

        grand_total += total_price

        order_items.append({
            "item_id": item_id,
            "item_name": food["item_name"],
            "quantity": quantity,
            "unit_price": float(unit_price),
            "total_price": float(total_price)
        })

    return {
        "success": True,
        "items": order_items,
        "grand_total": float(grand_total),
        "currency": "PKR"
    }


# Part 4

# Helper: Convert a Python value into a Google Sheets cell
def make_cell(value):

    if isinstance(value, (int, float)):

        return {
            "userEnteredValue": {
                "numberValue": value
            }
        }

    return {
        "userEnteredValue": {
            "stringValue": str(value)
        }
    }


# Place a confirmed order
def place_order(
    customer_name,
    customer_phone,
    items,
    confirmed_total,
    confirmed_items=None
):


    validation = validate_customer_details(
        customer_name,
        customer_phone
    )

    if not validation["success"]:
        return validation

    customer_name = validation["customer_name"]
    customer_phone = validation["customer_phone"]


    with ORDER_LOCK:

        # Recalculate using latest prices and quantities
        order = calculate_order_total(items)

        if not order["success"]:
            return order




        # Check individual confirmed item prices
        if confirmed_items is not None:

            old_prices = {
                item["item_id"]: (
                    item["quantity"],
                    Decimal(str(item["unit_price"]))
                )
                for item in confirmed_items
            }

            new_prices = {
                item["item_id"]: (
                    item["quantity"],
                    Decimal(str(item["unit_price"]))
                )
                for item in order["items"]
            }

            if old_prices != new_prices:

                return {
                    "success": False,
                    "message": (
                        "Food prices or quantities have changed. "
                        "Please review the updated order."
                    ),
                    "updated_order": order
                }


        # Ensure the customer-approved total is still valid
        if Decimal(str(confirmed_total)) != Decimal(
            str(order["grand_total"])
        ):

            return {
                "success": False,
                "message": (
                    "Order price has changed. "
                    "Please confirm the updated total."
                ),
                "updated_order": order
            }

        spreadsheet = connect_google_sheets()

        orders_sheet = spreadsheet.worksheet(
            ORDERS_SHEET
        )

        inventory_sheet = spreadsheet.worksheet(
            INVENTORY_SHEET
        )

        # Read the latest inventory rows
        inventory_rows = inventory_sheet.get_all_values()

        inventory_map = {}

        for row_number, row in enumerate(
            inventory_rows[1:], start=2
        ):

            if row and row[0]:

                inventory_map[row[0]] = {
                    "row_number": row_number,
                    "available": int(row[2])
                }

        order_id = generate_order_id()

        pakistan_timezone = timezone(
            timedelta(hours=5)
        )

        order_date = datetime.now(
            pakistan_timezone
        ).strftime("%Y-%m-%d %H:%M:%S")

        order_rows = []
        requests = []

        for item in order["items"]:

            item_id = item["item_id"]
            quantity = item["quantity"]

            if item_id not in inventory_map:

                return {
                    "success": False,
                    "message": "Inventory record not found."
                }

            stock = inventory_map[item_id]

            if quantity > stock["available"]:

                return {
                    "success": False,
                    "message": (
                        f"Insufficient stock for "
                        f"{item['item_name']}."
                    )
                }

            new_quantity = (
                stock["available"] - quantity
            )

            # Prepare new order row
            order_rows.append([
                order_id,
                order_date,
                customer_name,
                customer_phone,
                item_id,
                item["item_name"],
                quantity,
                item["unit_price"],
                item["total_price"],
                "Confirmed"
            ])

            # Prepare inventory update
            requests.append({
                "updateCells": {
                    "range": {
                        "sheetId": inventory_sheet.id,
                        "startRowIndex": (
                            stock["row_number"] - 1
                        ),
                        "endRowIndex": stock["row_number"],
                        "startColumnIndex": 2,
                        "endColumnIndex": 3
                    },
                    "rows": [{
                        "values": [
                            make_cell(new_quantity)
                        ]
                    }],
                    "fields": "userEnteredValue"
                }
            })

        # Prepare order records
        requests.append({
            "appendCells": {
                "sheetId": orders_sheet.id,
                "rows": [
                    {
                        "values": [
                            make_cell(value)
                            for value in row
                        ]
                    }
                    for row in order_rows
                ],
                "fields": "userEnteredValue"
            }
        })

        # Save orders and inventory in one batch
        spreadsheet.batch_update({
            "requests": requests
        })

        return {
            "success": True,
            "message": "Order placed successfully.",
            "order_id": order_id,
            "order_date": order_date,
            "customer_name": customer_name,
            "items": order["items"],
            "grand_total": order["grand_total"],
            "currency": "PKR",
            "status": "Confirmed"
        }


# Part 5


# Retrieve order details
def get_order_details(order_id, customer_phone):

    orders = get_orders_data()

    order_id = str(order_id).strip().upper()
    validation = validate_customer_details(
        "Customer",
        customer_phone
    )

    if not validation["success"]:
        return validation

    customer_phone = validation["customer_phone"]

    matching_orders = []

    for order in orders:

        if (
            str(order["order_id"]) == order_id
            and str(order["customer_phone"]) == customer_phone
        ):

            matching_orders.append(order)

    if not matching_orders:

        return {
            "success": False,
            "message": "Order not found."
        }

    items = []
    grand_total = Decimal("0")

    for order in matching_orders:

        items.append({
            "item_name": order["item_name"],
            "quantity": order["quantity"],
            "unit_price": order["unit_price"],
            "total_price": order["total_price"],
            "status": order["status"]
        })

        grand_total += Decimal(
            str(order["total_price"])
        )

    return {
        "success": True,
        "order_id": order_id,
        "order_date": matching_orders[0]["order_date"],
        "customer_name": matching_orders[0]["customer_name"],
        "items": items,
        "grand_total": float(grand_total),
        "currency": "PKR"
    }
