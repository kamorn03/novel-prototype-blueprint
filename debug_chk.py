from dotenv import load_dotenv
load_dotenv()
from database import get_database

db = get_database()
proj = db.get_project('24dd8285eea14e5db1ee67c0ee095611')
if proj:
    print(f"Project Title: {proj.title}")
    print(f"Chapter Count: {len(proj.chapters)}")
    for ch in proj.chapters:
        print(f"Ch {ch.order}: Title='{ch.title}', Generated={ch.generated}, ContentLen={len(ch.content)}")
else:
    print("Project not found")
