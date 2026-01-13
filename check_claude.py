import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

api_key = os.getenv("CLAUDE_API_KEY")
if not api_key:
    print("CRITICAL: CLAUDE_API_KEY not found in env.")
    exit(1)

models_to_test = [
    "claude-3-5-sonnet-latest",
    "claude-3-5-sonnet-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229",
    "claude-3-haiku-20240307"
]

print(f"Testing API Key: {api_key[:5]}...{api_key[-4:]}")

for model in models_to_test:
    print(f"\nTesting model: {model}")
    try:
        llm = ChatAnthropic(model=model, api_key=api_key)
        res = llm.invoke("Hello, are you there?")
        print(f"✅ SUCCESS: {model}")
        print(f"Response: {res.content}")
        break # Found a working one
    except Exception as e:
        print(f"❌ FAILED: {model}")
        print(f"Error: {e}")
