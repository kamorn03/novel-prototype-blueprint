from prompten.agents import TeacherAgent
from prompten.dataset import DatasetLogger
import logging

logging.basicConfig(level=logging.INFO)

print("Starting Isolation Test...")

# 1. Test Dataset Logger
logger = DatasetLogger("test_dataset.jsonl")
logger.log_entry("proj1", "ch1", "ctx", "draft", "feedback", 8, "final")
print("Logged entry. Checking file...")
try:
    with open("test_dataset.jsonl", "r") as f:
        print(f"File content: {f.read().strip()}")
except Exception as e:
    print(f"File read failed: {e}")

# 2. Test Teacher Mock Scoring
print("\nTesting Teacher Mock...")
teacher = TeacherAgent(mock=True)
# Score
sc = teacher.rate_quality("some content", [])
print(f"Score Result: {sc}")
# Critique
cr = teacher.critique_chapter("content", "title")
print(f"Critique Result: {cr}")
