
# Helper function for creating tool definitions
def define_tool(name, description, properties=None, required=None):

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties or {},
                "required": required or [],
                "additionalProperties": False
            }
        }
    }


# Reusable order items schema
ORDER_ITEMS = {
    "type": "array",
    "description": "List of requested food items.",
    "items": {
        "type": "object",
        "properties": {
            "item_id": {
                "type": "string",
                "description": "Food item ID from the menu."
            },
            "quantity": {
                "type": "integer",
                "description": "Requested positive quantity."
            }
        },
        "required": ["item_id", "quantity"],
        "additionalProperties": False
    }
}


TOOLS = [

    # Tool 1: Complete menu
    define_tool(
        "get_menu",
        "Retrieve the current restaurant menu and prices."
    ),

    # Tool 2: Search food
    define_tool(
        "search_food_item",
        "Search the menu using a food name.",
        {
            "food_name": {
                "type": "string"
            }
        },
        ["food_name"]
    ),

    # Tool 3: Food price
    define_tool(
        "get_food_price",
        "Retrieve the current price of a food item.",
        {
            "food_name": {
                "type": "string"
            }
        },
        ["food_name"]
    ),

    # Tool 4: Check availability
    define_tool(
        "check_availability",
        "Check whether a requested food quantity is available.",
        {
            "item_id": {
                "type": "string"
            },
            "quantity": {
                "type": "integer"
            }
        },
        ["item_id", "quantity"]
    ),

    # Tool 5: Available foods
    define_tool(
        "get_available_foods",
        "Retrieve all currently available food items."
    ),

    # Tool 6: Calculate order
    define_tool(
        "calculate_order_total",
        "Validate requested items and calculate current order total.",
        {
            "items": ORDER_ITEMS
        },
        ["items"]
    ),

    # Tool 7: Prepare order
    define_tool(
        "prepare_order",
        "Prepare an order for customer confirmation. "
        "This does not place or save the order.",
        {
            "customer_name": {
                "type": "string"
            },
            "customer_phone": {
                "type": "string"
            },
            "items": ORDER_ITEMS
        },
        ["customer_name", "customer_phone", "items"]
    ),

    # Tool 8: Order details
    define_tool(
        "get_order_details",
        "Retrieve an order using its ID and customer phone number.",
        {
            "order_id": {
                "type": "string"
            },
            "customer_phone": {
                "type": "string"
            }
        },
        ["order_id", "customer_phone"]
    )
]
