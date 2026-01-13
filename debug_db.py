import os
import logging
from dotenv import load_dotenv
from database import get_database
from prompten.storage import Project, Corpus
from prompten.workflow import WorkflowManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_db():
    load_dotenv()
    db = get_database()
    
    print("Checking Corpus...")
    corpus = db.get_corpus("default_corpus")
    print(f"Corpus exists: {corpus is not None}")
    
    if not corpus:
        print("Creating Corpus...")
        db.save_corpus(Corpus(corpus_id="default_corpus", folder_path=".", chunks=[]))
        print("Corpus Created.")
        
    print("Checking Preset...")
    preset = db.get_preset("default_preset")
    print(f"Preset exists: {preset is not None}")
    
    if not preset:
        print("Creating Preset...")
        db.save_preset("default_preset", {"description": "test"})
        print("Preset Created.")
        
    print("Creating Project...")
    try:
        manager = WorkflowManager()
        pid = manager.create_project("Debug Project")
        print(f"Project Created: {pid}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_db()
