from dotenv import load_dotenv
load_dotenv()
from prompten.agents import TeacherAgent

print("Initializing TeacherAgent (Real Mode)...")
try:
    teacher = TeacherAgent(mock=False)
    # Check if model attr exists on the ChatAnthropic object (it usually does as .model)
    if hasattr(teacher.llm, "model"):
        print(f"Agent Model ID: {teacher.llm.model}")
    
    print("Sending test message...")
    response = teacher.llm.invoke("Tesing connection. Reply with 'OK'.")
    print(f"Response: {response.content}")

except Exception as e:
    print(f"FAILED: {e}")
