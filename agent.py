import datetime
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load your API key from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


# 2. Define "Tools" (Python functions the AI agent can choose to run)
def get_current_time() -> str:
    """Returns the current local date and time."""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def save_note(filename: str, content: str) -> str:
    """Saves text content into a local file on the computer."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully saved note to {filename}"


def calculate_math(expression: str) -> str:
    """Evaluates a basic math expression like '250 * 4 + 100'."""
    try:
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in math expression."
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Math error: {e}"


# 3. Configure the Agent with instructions and its list of tools
config = types.GenerateContentConfig(
    system_instruction=(
        "You are a helpful AI assistant and agent. "
        "Whenever the user asks for the current time, math calculations, "
        "or wants to save a note to a file, use your tools to do it."
    ),
    tools=[get_current_time, save_note, calculate_math],
    temperature=0.2,
)

# 4. Start the chat session with memory
chat = client.chats.create(model="gemini-3.5-flash-lite", config=config)

print("=========================================")
print("AI Agent is running! Type 'exit' to quit.")
print("=========================================\n")

while True:
    user_input = input("You: ")
    if user_input.strip().lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    if not user_input.strip():
        continue

    # The agent automatically decides if it needs to run a Python function
    response = chat.send_message(user_input)
    print(f"\nAgent: {response.text}\n")