# This is second program in which when sometime we need to add prompt large files
# version of propts on that time we need to create in seperate file
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

# 1. Load prompt text from file
with open("prompt_template.txt", "r", encoding="utf-8") as file:
    prompt_text = file.read()

# 2. Create prompt template from file content
prompt = PromptTemplate.from_template(prompt_text)

# 3. Create the LLM
llm = ChatOpenAI()

# 4. Create the chain
chain = prompt | llm

# 5. Run the chain with dynamic values
response = chain.invoke({
    "role": "teacher",
    "topic": "dynamic prompting in LangChain",
    "tone": "simple and beginner-friendly",
    "audience": "new Python learners"
})

print(response.content)

#Loading a prompt template from a file#
#👉 Filling it with values#
#👉 Sending it to an AI model#
#👉 Printing the response#