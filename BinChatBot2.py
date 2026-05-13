import streamlit as st
import re

# -----------------------------
# Fake DB
# -----------------------------
ORDER_DB = {
    "A100": {"item": "Laptop", "status": "Delivered"},
    "A200": {"item": "Headphones", "status": "Shipped"},
    "A300": {"item": "Keyboard", "status": "Processing"},
}

# -----------------------------
# Intent Detection
# -----------------------------
def detect_intent(message):
    msg = message.lower()
    if "refund" in msg:
        return "refund"
    if "cancel" in msg:
        return "cancel"
    if "complain" in msg or "complaint" in msg:
        return "complain"
    return "status"

# -----------------------------
# Extract Order ID
# -----------------------------
def extract_order_id(message):
    match = re.search(r"A\d{3}", message.upper())
    return match.group(0) if match else None

# -----------------------------
# Tool Functions
# -----------------------------
def get_status(order_id):
    return ORDER_DB.get(order_id, {"status": "Not Found"})

def refund_order(order_id):
    return {"order_id": order_id, "result": "Refund initiated"}

def cancel_order(order_id, reason):
    return {"order_id": order_id, "result": "Cancellation requested", "reason": reason}

def complain_order(order_id, description):
    return {"order_id": order_id, "result": "Complaint registered", "description": description}

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Order Support", layout="wide")

# -----------------------------
# INITIALIZE MEMORY
# -----------------------------
if "chat" not in st.session_state:
    st.session_state.chat = [("bot", "How can I help you?")]  # FIRST MESSAGE RIGHT SIDE

if "pending_reason" not in st.session_state:
    st.session_state.pending_reason = None  # store pending action (cancel/complain)

if "pending_order" not in st.session_state:
    st.session_state.pending_order = None

# -----------------------------
# LEFT SIDEBAR BUTTONS
# -----------------------------
st.sidebar.title("Order Actions")

status_btn = st.sidebar.button("Order Status")
refund_btn = st.sidebar.button("Order Refund")
cancel_btn = st.sidebar.button("Order Cancel")
complain_btn = st.sidebar.button("Order Complain")

# -----------------------------
# DISPLAY CHAT
# -----------------------------
for role, text in st.session_state.chat:
    if role == "user":
        st.markdown(
            f"<div style='text-align:center; background:#DCF8C6; padding:10px; "
            f"border-radius:10px; margin:5px 0; width:30%'>{text}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div style='text-align:center; background:#F1F0F0; padding:10px; "
            f"border-radius:10px; margin:5px 0; width:30%;'>{text}</div><br>",
            unsafe_allow_html=True,
        )

# -----------------------------
# SIDEBAR BUTTON ACTIONS
# -----------------------------
if status_btn:
    st.session_state.chat.append(("user", "Check order status"))
    st.session_state.chat.append(("bot", "Please type your order ID like A100"))
    st.rerun()

if refund_btn:
    st.session_state.chat.append(("user", "Refund my order"))
    st.session_state.chat.append(("bot", "Please type your order ID like A100"))
    st.rerun()

if cancel_btn:
    st.session_state.chat.append(("user", "Cancel my order"))
    st.session_state.chat.append(("bot", "Please type your order ID like A100"))
    st.rerun()

if complain_btn:
    st.session_state.chat.append(("user", "I want to complain"))
    st.session_state.chat.append(("bot", "Please type your order ID like A100"))
    st.rerun()

# -----------------------------
# CHAT INPUT
# -----------------------------
user_msg = st.chat_input("Type your message…")

if user_msg:
    st.session_state.chat.append(("user", user_msg))

    # If waiting for description (cancel or complain)
    if st.session_state.pending_reason:
        order_id = st.session_state.pending_order
        reason = user_msg

        if st.session_state.pending_reason == "cancel":
            reply = cancel_order(order_id, reason)
        else:
            reply = complain_order(order_id, reason)

        st.session_state.chat.append(("bot", str(reply)))

        # Reset pending state
        st.session_state.pending_reason = None
        st.session_state.pending_order = None

        st.rerun()

    # Normal flow
    intent = detect_intent(user_msg)
    order_id = extract_order_id(user_msg)

    if not order_id:
        st.session_state.chat.append(("bot", "Please provide a valid order ID like A100"))
        st.rerun()

    if intent == "status":
        reply = f"Status for {order_id}: {get_status(order_id)['status']}"

    elif intent == "refund":
        reply = refund_order(order_id)

    elif intent == "cancel":
        st.session_state.pending_reason = "cancel"
        st.session_state.pending_order = order_id
        reply = f"Please describe why you want to cancel order {order_id}"

    else:  # complain
        st.session_state.pending_reason = "complain"
        st.session_state.pending_order = order_id
        reply = f"Please describe your complaint for order {order_id}"

    st.session_state.chat.append(("bot", str(reply)))
    st.rerun()
