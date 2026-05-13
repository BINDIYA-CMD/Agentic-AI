import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# App title
st.title("OpenAI Chatbot")

# User input
user_prompt = st.text_input("Enter your prompt:")

# Button click
if st.button("Generate Response"):

    if user_prompt:

        # Send request to OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        # Extract AI response
        ai_response = response.choices[0].message.content

        # Display response
        st.subheader("AI Response:")
        st.write(ai_response)

    else:
        st.warning("Please enter a prompt.")