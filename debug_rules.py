from dotenv import load_dotenv
load_dotenv()
from database import get_database

db = get_database()
pid = '24dd8285eea14e5db1ee67c0ee095611'
rules = db.get_writing_rules(pid)
print(f"Rules Count: {len(rules)}")
for r in rules:
    print(f"Rule: {r.description[:50]}...")
