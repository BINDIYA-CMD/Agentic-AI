"""
DEMO 2: Decompose → Solve → Verify Reasoning Scaffold
Module 1: LLM Foundations & Prompt Engineering
---------------------------------------------------------
Goal: Demonstrate a modern alternative to old-style Chain-of-Thought prompting.

Instead of asking the model to reveal private step-by-step reasoning, this demo
uses a structured reasoning scaffold:

1. DECOMPOSE: Break the task into clear subproblems and decision criteria.
2. SOLVE: Produce the recommendation using the given data and constraints.
3. VERIFY: Check the answer against constraints, risks, and edge cases.

Learners will see:
1. The difference between a direct answer and a structured reasoning scaffold.
2. How to guide reasoning without asking the model to expose hidden chain of thought.
3. How to make outputs more reliable for business and agentic workflows.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from a local .env file, if present
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to your .env file or environment variables."
    )

client = OpenAI(api_key=OPENAI_API_KEY)


def call_model(system_prompt: str, user_query: str, temperature: float = 0) -> str:
    """Calls the OpenAI Responses API and returns the text output."""
    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query},
        ],
        temperature=temperature,
    )
    return response.output_text


def run_reasoning_scaffold_demo(user_query: str) -> None:
    print(f"\n{'=' * 80}")
    print("USER QUERY")
    print(f"{'=' * 80}")
    print(user_query)

    # ----------------------------------------------------------------------
    # PART 1: DIRECT PROMPTING
    # ----------------------------------------------------------------------
    # This may produce a reasonable answer, but it can miss constraints,
    # trade-offs, or verification checks.
    print(f"\n{'-' * 80}")
    print("1. DIRECT RESPONSE")
    print(f"{'-' * 80}")

    direct_system_prompt = "Answer directly and briefly."
    direct_answer = call_model(direct_system_prompt, user_query)
    print(direct_answer)

    # ----------------------------------------------------------------------
    # PART 2: DECOMPOSE → SOLVE → VERIFY PROMPTING
    # ----------------------------------------------------------------------
    # This scaffold improves reliability without asking the model to expose
    # private chain-of-thought reasoning.
    print(f"\n{'-' * 80}")
    print("2. DECOMPOSE → SOLVE → VERIFY RESPONSE")
    print(f"{'-' * 80}")

    scaffold_system_prompt = """
You are a careful business reasoning assistant.

Do not reveal private chain-of-thought reasoning.
Instead, provide a concise, structured reasoning summary using this format:

DECOMPOSE
- Identify the objective.
- List the key constraints.
- Define the decision criteria.

SOLVE
- Apply the criteria to the data.
- Make a recommendation.
- Explain the recommendation with concise, visible justification.

VERIFY
- Check whether the recommendation satisfies every constraint.
- Highlight any risks, assumptions, or edge cases.
- Provide the final answer in one clear sentence.

Keep the answer practical, concise, and suitable for a business user.
""".strip()

    scaffolded_answer = call_model(scaffold_system_prompt, user_query)
    print(scaffolded_answer)


# --------------------------------------------------------------------------
# MODERATELY COMPLEX EXAMPLE PROBLEM
# --------------------------------------------------------------------------
# This problem is intentionally more realistic than a simple arithmetic puzzle.
# It requires the model to balance multiple constraints: budget, SLA, impact,
# business value, and operational risk.

business_problem = """
You are helping a product operations team prioritize customer support fixes for
an AI recruitment platform. The team has only 20 engineering hours available
this week and wants to maximize business impact while reducing urgent risk.

There are four possible fixes:

A. Resume parser bug
- Effort: 8 hours
- Impact: High
- Affects: 3 enterprise customers
- Risk if delayed: Candidates may be missed in shortlisting
- SLA: Must be addressed within 5 business days

B. Interview scheduling timezone issue
- Effort: 6 hours
- Impact: Medium
- Affects: 1 enterprise customer and 12 SMB customers
- Risk if delayed: Interview no-shows may increase
- SLA: Must be addressed within 3 business days

C. Analytics dashboard export issue
- Effort: 5 hours
- Impact: Low
- Affects: 8 SMB customers
- Risk if delayed: Reporting inconvenience
- SLA: No strict SLA

D. Candidate ranking explanation issue
- Effort: 10 hours
- Impact: High
- Affects: 2 enterprise customers
- Risk if delayed: Trust and compliance concerns during customer demos
- SLA: Must be addressed within 4 business days

Rules:
1. Do not exceed 20 engineering hours.
2. At least one high-impact enterprise issue must be selected.
3. Any selected set should reduce the highest operational and customer-risk items.
4. If two options are close, prefer the one with stricter SLA or higher enterprise impact.

Which fixes should the team prioritize this week, and why?
""".strip()


if __name__ == "__main__":
    run_reasoning_scaffold_demo(business_problem)
