import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ---------------------------------------------------
# Load API Key
# ---------------------------------------------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------------------------------------------------
# Fake DB
# ---------------------------------------------------
ORDER_DB = {
    "A100": {"item": "Laptop", "status": "Delivered", "eta": "2026-05-08"},
    "A200": {"item": "Headphones", "status": "Shipped", "eta": "2026-05-12"},
    "A300": {"item": "Keyboard", "status": "Processing", "eta": None},
}

# ---------------------------------------------------
# Tool Schema
# ---------------------------------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Retrieve order status from database",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"}
                },
                "required": ["order_id"]
            }
        }
    }
]

# ---------------------------------------------------
# Tool Function
# ---------------------------------------------------
def get_order_status(order_id: str):
    return ORDER_DB.get(order_id, {"status": "Not Found", "eta": None})

# ---------------------------------------------------
# Safe JSON decode
# ---------------------------------------------------
def decode_args(raw):
    try:
        args = json.loads(raw)
        if isinstance(args, str):
            args = json.loads(args)
        return args
    except:
        return {}

# ---------------------------------------------------
# Streamlit UI
# ---------------------------------------------------
st.set_page_config(page_title="AI Order Support", layout="wide")

# Sidebar greeting
st.sidebar.title("🤖 Customer Support Agent")
st.sidebar.write("How can I help you")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": "You must always return final answers in json format."
        },
        {
            "role": "assistant",
            "content": "Hello BinDiya, how can I help you today"
        }
    ]

# Display chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(
            f"<div style='text-align:right; background:#DCF8C6; padding:10px; "
            f"border-radius:10px; margin:5px 0;'>{msg['content']}</div>",
            unsafe_allow_html=True
        )
    elif msg["role"] != "system":
        st.markdown(
            f"<div style='text-align:left; background:#F1F0F0; padding:10px; "
            f"border-radius:10px; margin:5px 0;'>{msg['content']}</div>",
            unsafe_allow_html=True
        )

# Chat input
user_input = st.chat_input("Ask about your order status…")

if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    # FIRST CALL (assistant may request tool)
    # FIRST CALL (assistant may request tool)
first = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=st.session_state.messages,
    tools=tools,
    tool_choice="auto"
)

assistant_msg = first.choices[0].message

# Append assistant message BEFORE tool
st.session_state.messages.append({
    "role": "assistant",
    "content": assistant_msg.content,
    "tool_calls": assistant_msg.tool_calls
})

# If tool call exists
if assistant_msg.tool_calls:
    for call in assistant_msg.tool_calls:

        args = decode_args(call.function.arguments)
        order_id = args.get("order_id")

        tool_result = get_order_status(order_id)

        # Append tool message immediately after assistant tool_calls
        st.session_state.messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": json.dumps(tool_result)
        })

        # FINAL CALL (structured JSON)
        final = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=st.session_state.messages
        )

        final_msg = final.choices[0].message

        st.session_state.messages.append({
            "role": "assistant",
            "content": final_msg.content
        })

        st.rerun()

    else:
        # Normal assistant message
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_msg.content
        })
        st.rerun()
