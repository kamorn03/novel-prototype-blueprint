from dotenv import load_dotenv
load_dotenv()
from database import get_database

db = get_database()
pid = '24dd8285eea14e5db1ee67c0ee095611'
print(f"Updating project {pid} chapter 1...")
db.update_chapter_content(pid, 1, "MANUAL UPDATE TEST")
print("Update called. Checking...")

proj = db.get_project(pid)
print(f"Content: {proj.chapters[0].content}")
