#This is first program of agentic ai in which we are creating agent in which we enter prompt and its passed
# from LLM to web search but prompt is dynamic
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
# Load environment variables from a local .env file (if present)    
load_dotenv()
# Load a secret key into memory of program

# 1. Create the prompt template
prompt = PromptTemplate.from_template(
    """
    You are a {role}.

    Explain the topic: {topic}

    Use a {tone} tone.
    Keep the answer suitable for {audience}.
    """
)

# 2. Create the LLM
llm = ChatOpenAI(model="gpt-4o-mini")

# 3. Create the chain
chain = prompt | llm

# 4. Run the chain with dynamic values
response = chain.invoke({
    "role": "teacher",
    "topic": "dynamic prompting in LangChain",
    "tone": "simple and beginner-friendly",
    "audience": "new Python learners"
})

print(response.content)