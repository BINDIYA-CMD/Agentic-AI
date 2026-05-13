"""
GENERIC INVOICE EXTRACTION DEMO
--------------------------------

This program extracts invoice data from any text-based PDF invoice
and returns a flexible JSON structure.

It demonstrates two approaches:

1. LangChain JSON parsing
2. OpenAI LLM-based JSON parsing

The JSON structure is not hard-coded to one invoice template.
The model decides the appropriate keys based on the invoice content.
"""

import os
import json
import fitz  # PyMuPDF
from dotenv import load_dotenv

from openai import OpenAI

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


# ---------------------------------------------------------
# 1. INITIALIZATION
# ---------------------------------------------------------

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set. Add it to your .env file.")

openai_client = OpenAI(api_key=OPENAI_API_KEY)


# ---------------------------------------------------------
# 2. PDF TEXT EXTRACTION
# ---------------------------------------------------------

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from a text-based PDF invoice.

    Note:
    - This works for digitally generated PDFs.
    - For scanned invoices, OCR would be needed.
    """

    doc = fitz.open(pdf_path)
    full_text = []

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text()
        full_text.append(f"\n--- PAGE {page_number} ---\n{text}")

    return "\n".join(full_text)


# ---------------------------------------------------------
# 3. APPROACH 1: LANGCHAIN JSON PARSING
# ---------------------------------------------------------

def extract_invoice_with_langchain(invoice_text: str) -> dict:
    """
    Uses LangChain's JsonOutputParser.

    The JSON schema is flexible.
    The model decides which fields are relevant based on the invoice.
    """

    parser = JsonOutputParser()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
You are an invoice data extraction agent.

Extract the invoice information from the provided invoice text.

Return a valid JSON object.

Do not use a fixed schema. Instead, create a natural JSON structure
based on the information actually present in the invoice.

General guidance:
- Preserve invoice numbers, account numbers, dates, tax names, payment references, and currency exactly as shown.
- Convert amounts to numbers wherever possible.
- Group related information logically.
- Use nested objects and arrays where useful.
- Do not invent missing information.
- If a section is not present, omit it.
- Return only valid JSON.
"""
        ),
        (
            "user",
            "Invoice text:\n\n{invoice_text}"
        )
    ])

    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0
    )

    chain = prompt | llm | parser

    result = chain.invoke({
        "invoice_text": invoice_text
    })

    return result


# ---------------------------------------------------------
# 4. APPROACH 2: OPENAI LLM-BASED JSON PARSING
# ---------------------------------------------------------

def extract_invoice_with_openai_json(invoice_text: str) -> dict:
    """
    Uses OpenAI's JSON response mode.

    This does not enforce a fixed schema.
    It asks the model to return a valid JSON object.
    """

    response = openai_client.chat.completions.create(
        model="gpt-4o",
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": """
You are an invoice data extraction agent.

Extract the invoice information from the provided invoice text.

Return a valid JSON object.

Do not use a fixed schema. Instead, create a natural JSON structure
based on the information actually present in the invoice.

General guidance:
- Preserve invoice numbers, account numbers, dates, tax names, payment references, and currency exactly as shown.
- Convert amounts to numbers wherever possible.
- Group related information logically.
- Use nested objects and arrays where useful.
- Do not invent missing information.
- If a section is not present, omit it.
- Return only valid JSON.
"""
            },
            {
                "role": "user",
                "content": f"Invoice text:\n\n{invoice_text}"
            }
        ]
    )

    raw_json = response.choices[0].message.content

    return json.loads(raw_json)


# ---------------------------------------------------------
# 5. DEMO RUNNER
# ---------------------------------------------------------

def run_demo(pdf_path: str):
    print("\nExtracting text from PDF...")
    invoice_text = extract_text_from_pdf(pdf_path)

    print("\n" + "=" * 80)
    print("APPROACH 1: LANGCHAIN JSON PARSER")
    print("=" * 80)

    langchain_result = extract_invoice_with_langchain(invoice_text)

    print("\n--- LangChain Extracted JSON ---")
    print(json.dumps(langchain_result, indent=4))

    print("\n" + "=" * 80)
    print("APPROACH 2: OPENAI JSON MODE")
    print("=" * 80)

    openai_result = extract_invoice_with_openai_json(invoice_text)

    print("\n--- OpenAI Extracted JSON ---")
    print(json.dumps(openai_result, indent=4))

    with open("invoice_langchain_generic.json", "w", encoding="utf-8") as f:
        json.dump(langchain_result, f, indent=4)

    with open("invoice_openai_generic.json", "w", encoding="utf-8") as f:
        json.dump(openai_result, f, indent=4)

    print("\nSaved outputs:")
    print("- invoice_langchain_generic.json")
    print("- invoice_openai_generic.json")


# ---------------------------------------------------------
# 6. EXECUTION
# ---------------------------------------------------------

if __name__ == "__main__":
    PDF_PATH = "INV05255081_A01533986_05072026.pdf"
    run_demo(PDF_PATH)