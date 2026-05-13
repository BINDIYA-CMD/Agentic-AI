import streamlit as st

# -----------------------------
# Fake order history (tool data)
# -----------------------------
ORDER_HISTORY = [
    {"order_id": "A100", "item": "Laptop", "status": "Delivered"},
    {"order_id": "A200", "item": "Headphones", "status": "Shipped"},
    {"order_id": "A300", "item": "Keyboard", "status": "Processing"},
]

# -----------------------------
# Sidebar Activity Logger
# -----------------------------
if "activity" not in st.session_state:
    st.session_state.activity = []

def log(action):
    st.session_state.activity.append(action)

# -----------------------------
# Page Setup
# -----------------------------
st.set_page_config(page_title="AI Support Agent", layout="wide")

st.markdown("""
    <div style='text-align:center; padding:20px;'>
        <h1 style='color:#4A90E2;'>🤖 AI Customer Support Agent</h1>
        <p style='font-size:18px;'>How can I help you today</p>
    </div>
""", unsafe_allow_html=True)

# -----------------------------
# State-style question box
# -----------------------------
st.markdown("""
    <div style="
        background:#f0f4ff;
        padding:20px;
        border-radius:12px;
        border-left:6px solid #4A90E2;
        margin-bottom:20px;
    ">
        <h3 style="margin:0;">What do you want from me</h3>
    </div>
""", unsafe_allow_html=True)

# -----------------------------
# Vertical Options
# -----------------------------
choice = st.radio(
    "Select an option:",
    ["Order Status", "Order Refund", "Order Complaint", "Order Cancel"],
    index=None,
)

if choice:
    log(f"Selected: {choice}")

# -----------------------------
# Logic for each option
# -----------------------------
if choice == "Order Status":
    st.subheader("📦 Last Order Status")

    last_order = ORDER_HISTORY[-1]

    st.markdown(f"""
        <div style='padding:15px; border:1px solid #ddd; border-radius:10px; background:#fff;'>
            <b>Order ID:</b> {last_order['order_id']}<br>
            <b>Item:</b> {last_order['item']}<br>
            <b>Status:</b> {last_order['status']}
        </div>
    """, unsafe_allow_html=True)

elif choice == "Order Refund":
    st.subheader("💰 Select an Order to Refund")

    st.write("Here are your previous orders:")

    order_ids = [o["order_id"] for o in ORDER_HISTORY]
    selected_order = st.selectbox("Which order do you want to refund", order_ids)

    if selected_order:
        log(f"Refund requested for: {selected_order}")
        st.success(f"Refund for order {selected_order} has been initiated.")

elif choice == "Order Complaint":
    st.subheader("⚠️ File a Complaint")
    complaint = st.text_area("Describe your issue")
    if st.button("Submit Complaint"):
        log("Complaint submitted")
        st.success("Your complaint has been submitted.")

elif choice == "Order Cancel":
    st.subheader("❌ Cancel an Order")

    order_ids = [o["order_id"] for o in ORDER_HISTORY]
    cancel_id = st.selectbox("Which order do you want to cancel", order_ids)

    if cancel_id:
        log(f"Cancel requested for: {cancel_id}")
        st.warning(f"Order {cancel_id} cancellation request submitted.")

# -----------------------------
# Sidebar Activity Log
# -----------------------------
st.sidebar.title("📝 Activity Log")
for entry in st.session_state.activity:
    st.sidebar.write(f"- {entry}")
