from dotenv import load_dotenv
load_dotenv()
from prompten.workflow import WorkflowManager
import logging

logging.basicConfig(level=logging.INFO)

print("Starting Integration Test: WorkflowManager...")
try:
    manager = WorkflowManager(mock=True)
    print("Manager initialized.")
    
    # Needs valid project ID
    pid = "24dd8285eea14e5db1ee67c0ee095611"
    
    print(f"Generating Ch 1 for {pid}...")
    content = manager.generate_single_chapter(pid, 1)
    
    print("\nGeneration Complete.")
    print(f"Content length: {len(content)}")
    print("Check fine_tuning_dataset.jsonl now.")
    
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
    import traceback
    traceback.print_exc()
