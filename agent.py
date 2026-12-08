
import json
import logging
import re

from config.settings import GROQ_MODEL, BASE_DIR
from services.groq_service import get_groq_client

from tools.tool_definitions import TOOLS

from tools.menu_tools import (
    get_menu,
    search_food_item,
    get_food_price
)

from tools.inventory_tools import (
    check_availability,
    get_available_foods
)

from tools.order_tools import (
    calculate_order_total,
    place_order,
    get_order_details,
    validate_customer_details
)


# Display tool execution in the terminal
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)





# Load system instructions from the prompts folder
PROMPT_PATH = BASE_DIR / "prompts" / "system_prompt.txt"

SYSTEM_PROMPT = PROMPT_PATH.read_text(
    encoding="utf-8"
)




class RestaurantAgent:

    def __init__(self):

        self.client = get_groq_client()

        self.pending_order = None

        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Map tool names to actual Python functions
        self.available_tools = {
            "get_menu": get_menu,
            "search_food_item": search_food_item,
            "get_food_price": get_food_price,
            "check_availability": check_availability,
            "get_available_foods": get_available_foods,
            "calculate_order_total": calculate_order_total,
            "prepare_order": self.prepare_order,
            "get_order_details": get_order_details
        }



    def prepare_order(
        self,
        customer_name,
        customer_phone,
        items
    ):

        # Remove any previous pending order
        self.pending_order = None

        validation = validate_customer_details(
            customer_name,
            customer_phone
        )

        if not validation["success"]:
            return validation

        order = calculate_order_total(items)

        if not order["success"]:
            return order

        self.pending_order = {
            "customer_name": validation["customer_name"],
            "customer_phone": validation["customer_phone"],
            "items": items,
            "confirmed_total": order["grand_total"],
            "quote": order
        }

        return {
            "success": True,
            "message": "Order prepared. Confirmation required.",
            "order": order
        }


    # Execute an approved Python tool
    
    def execute_tool(self, tool_name, arguments):

        logger.info("Executing tool: %s", tool_name)

        function = self.available_tools.get(tool_name)

        if function is None:
            return {
                "success": False,
                "message": "Unknown tool."
            }

        try:
            result = function(**arguments)
            return result

        except Exception as error:

            logger.error(
                "Tool failed: %s | Error type: %s",
                tool_name,
                type(error).__name__
            )

            return {
                "success": False,
                "message": "Unable to complete the request."
            }

    # Display the exact order awaiting confirmation
    def format_pending_order(self):

        pending = self.pending_order

        quote = pending["quote"]

        lines = [
            "Please review your order:",
            ""
        ]

        for item in quote["items"]:

            lines.append(
                f"{item['quantity']} x "
                f"{item['item_name']} - "
                f"Rs. {item['total_price']:,.2f}"
            )

        lines.append(
            f"\nTotal: Rs. {quote['grand_total']:,.2f}"
        )

        lines.append(
            f"Customer: {pending['customer_name']}"
        )

        lines.append(
            f"Phone: {pending['customer_phone']}"
        )

        lines.append(
            "\nType CONFIRM to place your order "
            "or CANCEL to discard it."
        )

        return "\n".join(lines)


    # Confirm and save the pending order
    def confirm_pending_order(self):

        if self.pending_order is None:

            return "There is no pending order to confirm."

        pending = self.pending_order

        # Clear pending order to prevent repeated confirmation
        self.pending_order = None

        try:

            result = place_order(
                customer_name=pending["customer_name"],
                customer_phone=pending["customer_phone"],
                items=pending["items"],
                confirmed_total=pending["confirmed_total"],
                confirmed_items=pending["quote"]["items"]
            )

        except Exception:

            return (
                "We could not verify whether the order "
                "was saved. Please contact the restaurant "
                "before trying again."
            )

        if not result["success"]:

            return (
                result["message"]
                + "\nPlease prepare your order again."
            )

        return (
            "Your order has been placed successfully!\n\n"
            f"Order ID: {result['order_id']}\n"
            f"Total: Rs. {result['grand_total']:,.2f}\n"
            f"Status: {result['status']}\n\n"
            "Thank you for your order!"
        )



    def live_tools(self, text):
        """Select relevant read tools for recognizable live-data questions."""
        text = text.casefold()
        if re.search(r"\b(order status|track|tracking)\b|آرڈر کی حیثیت", text):
            return []  # Let the model collect order ID and phone first.
        stock = re.search(r"\b(qty|quantity|quantities|stock|available|availability|servings|kitni|kitne|maujood)\b|مقدار|دستیاب", text)
        price = re.search(r"\b(price|prices|rate|rates|cost|menu|budget|under|total|qeemat|keemat|daam)\b|قیمت|مینو", text)
        names = set()
        if stock:
            names.update(["check_availability", "get_available_foods"])
        if price:
            names.update(["get_menu", "get_food_price", "search_food_item", "calculate_order_total", "get_available_foods"])
        return [tool for tool in TOOLS if tool["function"]["name"] in names]

    # Process customer messages
    def chat(self, user_input):

        user_input = user_input.strip()

        if not user_input:
            return "Please enter a message."

        command = user_input.lower()

        self.messages.append({
            "role": "user",
            "content": user_input
        })

        # Handle confirmation directly in Python
        if command == "confirm":

            reply = self.confirm_pending_order()

            self.messages.append({
                "role": "assistant",
                "content": reply
            })

            return reply

        # Cancel the pending order
        if command == "cancel":

            self.pending_order = None

            reply = "Your pending order has been discarded."

            self.messages.append({
                "role": "assistant",
                "content": reply
            })

            return reply

        # Invalidate old confirmation if the customer
        # sends a different message
        self.pending_order = None

        # Work on a temporary conversation
        # Retain six recent exchanges, not old raw tool results.
        self.messages = [self.messages[0]] + self.messages[1:][-13:]
        working_messages = self.messages.copy()
        required_tools = self.live_tools(user_input)
        required_names = {t["function"]["name"] for t in required_tools}
        fresh_success = set()
        if required_tools:
            working_messages.append({
                "role": "user",
                "content": "For this request, use fresh tool results, not historical prices or stock. Retrieve both price and stock if both are requested."
            })

        try:

            # Maximum number of tool-calling rounds
            for round_number in range(8):

                response = self.client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=working_messages,
                    tools=required_tools if required_tools and round_number == 0 else TOOLS,
                    tool_choice="required" if required_tools and round_number == 0 else "auto",
                    parallel_tool_calls=False,
                    temperature=0.2,
                    max_completion_tokens=2048
                )

                message = response.choices[0].message

                # No tool requested: return final answer
                if not message.tool_calls:

                    if required_names and not (fresh_success & required_names):
                        reply = "Current restaurant information is temporarily unavailable. Please try again."
                        self.messages.append({"role": "assistant", "content": reply})
                        return reply

                    reply = message.content or (
                        "How else can I help you?"
                    )


                    self.messages.append({
                        "role": "assistant",
                        "content": reply
                    })

                    return reply

                # Save assistant tool-call request
                working_messages.append({
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [
                        {
                            "id": call.id,
                            "type": "function",
                            "function": {
                                "name": call.function.name,
                                "arguments": call.function.arguments
                            }
                        }
                        for call in message.tool_calls
                    ]
                })

                # Execute requested tools
                for tool_call in message.tool_calls:

                    tool_name = tool_call.function.name

                    try:

                        arguments = json.loads(
                            tool_call.function.arguments
                        )

                        result = self.execute_tool(
                            tool_name,
                            arguments
                        )

                    except (ValueError, TypeError):

                        result = {
                            "success": False,
                            "message": "Invalid tool arguments."
                        }

                    if isinstance(result, dict) and result.get("success") is True:
                        fresh_success.add(tool_name)

                    # Send tool result back to Groq
                    working_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(
                            result,
                            ensure_ascii=False
                        )
                    })

                # Stop and request explicit confirmation
                if self.pending_order is not None:

                    reply = self.format_pending_order()


                    self.messages.append({
                        "role": "assistant",
                        "content": reply
                    })

                    return reply

            reply = (
                "Your request requires too many steps. "
                "Please try a simpler request."
            )

        except Exception as error:

            logger.warning("Agent request failed: %s", type(error).__name__)

            reply = (
                "I am temporarily unable to process "
                "your request. Please try again."
            )

        self.pending_order = None

        self.messages.append({
            "role": "assistant",
            "content": reply
        })

        return reply
