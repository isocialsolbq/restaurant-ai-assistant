from pathlib import Path
import streamlit as st
from agent import RestaurantAgent

st.set_page_config(page_title="Smart Restaurant | Online ordering", layout="wide", initial_sidebar_state="collapsed")
BASE_DIR = Path(__file__).resolve().parent
RESTAURANT_NAME = "Smart Restaurant"
WELCOME_MESSAGE = "Welcome to Smart Restaurant. What would you like to order today?"

st.markdown(f"<style>{(BASE_DIR / 'assets' / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

if "agent" not in st.session_state:
    st.session_state.agent = RestaurantAgent()
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

def reset_chat():
    st.session_state.agent = RestaurantAgent()
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

def process_message(user_message):
    if not user_message.strip():
        return
    st.session_state.messages.append({"role": "user", "content": user_message})
    with st.spinner("One moment..."):
        try:
            response = st.session_state.agent.chat(user_message)
        except Exception:
            response = ("Something went wrong. Please try again. If you were confirming an order, contact the restaurant before trying again.")
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

brand, action = st.columns([4, 1], vertical_alignment="center")
with brand:
    st.markdown('<div class="brand"><span class="brand-mark">SR</span><div><h1>Smart Restaurant</h1><p>Online ordering</p></div></div>', unsafe_allow_html=True)
with action:
    if st.button("New chat", key="new_chat", use_container_width=True, help="Clears this conversation and any unconfirmed order."):
        reset_chat()
        st.rerun()
# st.divider()
# st.caption("Automated ordering assistant · Please do not share passwords or payment card details.")

pending_order = st.session_state.agent.pending_order
if len(st.session_state.messages) == 1 and pending_order is None:
    st.markdown('<div class="welcome"><h2>What are you craving today?</h2><p>Browse the menu, choose your favourites or track an order.</p></div>', unsafe_allow_html=True)
    actions = [("View menu", "Show me your current menu."), ("Available today", "What food items are currently available?"), ("Find a meal", "Help me find a meal within my budget."), ("Track order", "I want to check my order status.")]
    for start in (0, 2):
        for col, (label, prompt) in zip(st.columns(2), actions[start:start+2]):
            with col:
                if st.button(label, key=label, use_container_width=True):
                    process_message(prompt)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"], unsafe_allow_html=False)

if pending_order is not None:
    quote = pending_order["quote"]
    with st.container(border=True):
        st.subheader("Review your order")
        for item in quote["items"]:
            left, right = st.columns([3, 2])
            left.write(f"{item['quantity']} × {item['item_name']}")
            right.write(f"Rs. {item['total_price']:,.2f}")
        st.divider()
        st.markdown(f"**Total: Rs. {quote['grand_total']:,.2f}**")
        st.text(f"Customer: {pending_order['customer_name']}")
        st.text(f"Phone: {pending_order['customer_phone']}")
        st.caption("Not placed yet. Confirm to complete your order. Sending another message may discard this quote.")
        confirm, cancel = st.columns(2)
        with confirm:
            if st.button("Confirm order", type="primary", use_container_width=True):
                process_message("CONFIRM")
        with cancel:
            if st.button("Cancel order", use_container_width=True):
                process_message("CANCEL")

user_input = st.chat_input("Type your message...")
if user_input:
    process_message(user_input)
