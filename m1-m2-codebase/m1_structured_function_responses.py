"""
DEMO 3 & 4: Combined Function Calling & JSON Structured Output
Module 1: LLM Foundations & Prompt Engineering
---------------------------------------------------------
Scenario: A Customer Support Agent checks an order status (Function Calling)
and then formats the final update as a machine-readable JSON (Structured Output).

Learners will see:
1. Secure key loading via dotenv.
2. Function schema definition and function call handling.
3. Using text={"format": {"type": "json_object"}} for the final step.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

# --- INITIALIZATION ---
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- 1. MOCK TOOL: DATABASE LOOKUP ---
def get_order_details(order_id):
    """Simulates fetching raw data from a database."""
    db = {
        "ORD-101": {"item": "Laptop", "price": 1200, "status": "Processing"},
        "ORD-202": {"item": "Smartphone", "price": 800, "status": "Shipped"}
    }
    return db.get(order_id, {"error": "Order not found"})

# --- 2. TOOL DEFINITION (SCHEMA) ---
tools = [
    {
        "type": "function",
        "name": "get_order_details",
        "description": "Retrieve item details and status for a specific order ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The order ID, e.g., ORD-101"
                }
            },
            "required": ["order_id"],
            "additionalProperties": False
        },
        "strict": True
    }
]


# --- Pydantic model for the structured output ---
class OrderOutput(BaseModel):
    id: str
    product: str
    total_cost: float
    current_status: str


def run_combined_demo(user_query):
    print(f"Step 1: Processing User Query -> '{user_query}'")

    # --- PHASE A: FUNCTION CALLING ---
    # The model identifies the intent and extracts the Order ID.
    response = client.responses.create(
        model="gpt-4o",
        input=user_query,
        tools=tools
    )

    # Find the function call from the Responses API output
    function_call = None
    for output_item in response.output:
        if output_item.type == "function_call":
            function_call = output_item
            break

    if function_call:
        args = json.loads(function_call.arguments)
        print(f"Agent decided to call: {function_call.name} with {args}")

        # Execute the local mock function
        raw_data = get_order_details(args["order_id"])
        print(f"Raw Database Result: {raw_data}")

        # --- PHASE B: STRUCTURED JSON OUTPUT ---
        # Now we take the raw data and force the AI to return clean JSON.
        print("\nStep 2: Formatting output into Structured JSON...")

        system_format_instruction = (
            "You are a data processing agent. Take the provided order data and "
            "convert it into a valid JSON object with keys: 'id', 'product', "
            "'total_cost', and 'current_status'."
        )

        final_response = client.responses.create(
            model="gpt-4o",
            text={"format": {"type": "json_object"}},
            input=[
                {
                    "role": "system",
                    "content": system_format_instruction
                },
                {
                    "role": "user",
                    "content": f"Format this data: {raw_data} for ID {args['order_id']}"
                }
            ]
        )

        # Parse and validate the final structured output using Pydantic
        structured_json = json.loads(final_response.output_text)
        
        try:
            order = OrderOutput(**structured_json)
            print("\n--- FINAL STRUCTURED OUTPUT (Validated) ---")
            # Pydantic v2: use model_dump_json instead of the deprecated .json()
            print(order.model_dump_json(indent=4))
        except ValidationError as e:
            print("Validation error parsing structured output:", e)
            print("Raw structured JSON:")
            print(json.dumps(structured_json, indent=4))

    else:
        print("No function call was made by the model.")


# --- EXECUTION ---
if __name__ == "__main__":
    run_combined_demo("Can you give me the details for order ORD-202?")