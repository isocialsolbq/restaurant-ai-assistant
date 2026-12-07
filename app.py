
import streamlit as st

from agent import RestaurantAgent


# Application configuration
st.set_page_config(
    page_title="Smart Restaurant AI Assistant",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)


RESTAURANT_NAME = "Smart Restaurant"

WELCOME_MESSAGE = (
    "Welcome to Smart Restaurant! 👋\n\n"
    "I am your AI-powered restaurant assistant. "
    "I can help you explore our menu, check food "
    "availability, recommend meals and place orders.\n\n"
    "How can I help you today?"
)



# Part 2


# Custom application styling
st.markdown(
    """
    <style>

    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .restaurant-header {
        background: linear-gradient(
            135deg, #9A3412, #EA580C
        );
        padding: 30px;
        border-radius: 16px;
        color: white;
        margin-bottom: 20px;
    }

    .restaurant-header h1 {
        color: white;
        font-size: 32px;
        margin: 0;
        padding: 0;
    }

    .restaurant-header p {
        color: #FFEDD5;
        margin-top: 8px;
        margin-bottom: 0;
    }

    div.stButton > button {
        border-radius: 10px;
        min-height: 45px;
    }

    [data-testid="stChatMessage"] {
        border-radius: 12px;
        padding: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# Part 3

# Initialize the AI agent for this session
if "agent" not in st.session_state:

    st.session_state.agent = RestaurantAgent()


# Initialize visible conversation history
if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]


# Reset conversation
def reset_chat():

    st.session_state.agent = RestaurantAgent()

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": WELCOME_MESSAGE
        }
    ]

# Part 4


# Process customer messages
def process_message(user_message):

    if not user_message.strip():
        return

    # Save customer message
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    # Communicate with our AI agent
    with st.spinner("Processing your request..."):

        try:

            response = st.session_state.agent.chat(
                user_message
            )

        except Exception:

            response = (
                "Something went wrong while processing "
                "your request. If you were confirming "
                "an order, please contact the restaurant "
                "before trying again."
            )

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    # Refresh the interface
    st.rerun()

# Part 5


# Sidebar
with st.sidebar:

    st.title("🍽️ Smart Restaurant")

    st.caption(
        "Your AI-powered dining assistant"
    )

    st.divider()

    st.subheader("Our Services")

    st.markdown(
        """
        - 📋 Explore our menu
        - 💰 Check current prices
        - 🍔 Check food availability
        - 💡 Get meal recommendations
        - 🛒 Place food orders
        - 📦 Track existing orders
        """
    )

    st.divider()

    st.subheader("Supported Languages")

    st.markdown(
        """
        - English
        - Urdu
        - Roman Urdu
        """
    )

    st.divider()

    if st.button(
        "➕ New Conversation",
        use_container_width=True
    ):

        reset_chat()

        st.rerun()

    st.caption(
        "Starting a new conversation discards "
        "any unconfirmed order."
    )

    st.divider()

    st.info(
        "Please do not share passwords, "
        "payment card details or other "
        "unnecessary personal information."
    )

    st.caption(
        "Powered by Groq AI and Google Sheets"
    )

    st.caption("Version 1.0 — Prototype")

# Part 6


# Restaurant header
st.markdown(
    """
    <div class="restaurant-header">
        <h1>🍽️ Smart Restaurant</h1>
        <p>
            Explore our menu, discover delicious meals
            and order through your AI assistant.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


st.subheader("How can we help you?")


# Quick action buttons
col1, col2, col3, col4 = st.columns(4)


with col1:

    if st.button(
        "📋 View Menu",
        use_container_width=True
    ):

        process_message(
            "Show me your current menu."
        )


with col2:

    if st.button(
        "🍔 Available Food",
        use_container_width=True
    ):

        process_message(
            "What food items are currently available?"
        )


with col3:

    if st.button(
        "💰 Budget Meal",
        use_container_width=True
    ):

        process_message(
            "Help me find a meal within my budget."
        )


with col4:

    if st.button(
        "📦 Track Order",
        use_container_width=True
    ):

        process_message(
            "I want to check my order status."
        )


st.divider()

st.subheader("Chat with our AI Assistant")


# Display conversation history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# Part 7


# Display pending order if one exists
pending_order = st.session_state.agent.pending_order


if pending_order is not None:

    st.divider()

    st.subheader("🛒 Review Your Order")

    quote = pending_order["quote"]

    st.write(
        "Please review your order before confirming."
    )

    # Display order items
    for item in quote["items"]:

        item_col, price_col = st.columns([3, 1])

        with item_col:

            st.write(
                f"{item['quantity']} × "
                f"{item['item_name']}"
            )

        with price_col:

            st.write(
                f"Rs. {item['total_price']:,.2f}"
            )

    st.divider()

    st.metric(
        "Grand Total",
        f"Rs. {quote['grand_total']:,.2f}"
    )

    st.text(
        f"Customer: {pending_order['customer_name']}"
    )

    st.text(
        f"Phone: {pending_order['customer_phone']}"
    )

    st.warning(
        "Your order has not been placed yet. "
        "Please confirm to complete your order."
    )

    confirm_col, cancel_col = st.columns(2)

    with confirm_col:

        if st.button(
            "✅ Confirm Order",
            type="primary",
            use_container_width=True
        ):

            process_message("CONFIRM")

    with cancel_col:

        if st.button(
            "❌ Cancel Order",
            use_container_width=True
        ):

            process_message("CANCEL")


# Customer chat input
user_input = st.chat_input(
    "Ask about our menu or place an order..."
)


if user_input:

    process_message(user_input)
