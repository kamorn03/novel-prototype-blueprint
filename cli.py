import argparse
import os
import sys
from dotenv import load_dotenv

from prompten.workflow import WorkflowManager
from init_db import init_database

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Prompten AI Novel Generator CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Generate Command (Legacy/Monolithic)
    generate_parser = subparsers.add_parser("generate", help="Generate a complete novel project (Auto)")
    generate_parser.add_argument("--input", "-i", required=True, help="Input directory containing requirements")
    generate_parser.add_argument("--title", "-t", required=True, help="Title of the novel")
    generate_parser.add_argument("--memory", action="store_true", help="Use in-memory storage")
    generate_parser.add_argument("--mock", action="store_true", help="Use mock responses")

    # Granular Commands
    # 1. Create Project
    create_parser = subparsers.add_parser("create-project", help="Create a new empty project")
    create_parser.add_argument("--title", "-t", required=True, help="Title of the novel")
    create_parser.add_argument("--memory", action="store_true", help="Use in-memory storage")

    # 2. Import Blueprint
    import_parser = subparsers.add_parser("import-blueprint", help="Import blueprint (world/char/outline) from folder")
    import_parser.add_argument("--project-id", "-p", required=True, help="Project ID")
    import_parser.add_argument("--input", "-i", required=True, help="Input directory with .md files")
    import_parser.add_argument("--memory", action="store_true", help="Use in-memory storage")

    # 3. Generate Chapter
    gen_chap_parser = subparsers.add_parser("gen-chapter", help="Generate a specific chapter")
    gen_chap_parser.add_argument("--project-id", "-p", required=True, help="Project ID")
    gen_chap_parser.add_argument("--chapter", "-c", required=True, type=int, help="Chapter number")
    gen_chap_parser.add_argument("--mock", action="store_true", help="Use mock responses")
    gen_chap_parser.add_argument("--memory", action="store_true", help="Use in-memory storage")
    gen_chap_parser.add_argument("--student-model", default="llama3.2:3b", help="Ollama model name for Student (default: llama3.2:3b)")


    # 4. List Projects
    subparsers.add_parser("list-projects", help="List all projects")

    # 5. Evaluate/Stats
    subparsers.add_parser("eval", help="Show training dataset stats")




    # Init DB Command
    subparsers.add_parser("init-db", help="Initialize the database schema")

    args = parser.parse_args()
    
    if hasattr(args, 'memory') and args.memory:
        if "DATABASE_URL" in os.environ:
            del os.environ["DATABASE_URL"]

    if args.command == "init-db":
        init_database()

    elif args.command == "create-project":
        manager = WorkflowManager() # No mock needed for DB ops
        pid = manager.create_project(args.title)
        print(f"✅ Project Created! ID: {pid}")
        print(f"Next: Import blueprint -> python cli.py import-blueprint --project-id {pid} --input <folder>")

    elif args.command == "import-blueprint":
        manager = WorkflowManager()
        try:
            manager.import_blueprint(args.project_id, args.input)
            print("✅ Blueprint Imported successfully!")
        except Exception as e:
            print(f"❌ Error importing blueprint: {e}")

    elif args.command == "gen-chapter":
        manager = WorkflowManager(mock=args.mock, student_model=args.student_model)
        try:
            content = manager.generate_single_chapter(args.project_id, args.chapter)
            print("✅ Chapter Generated!")
            print("Preview:")
            print(content[:500] + "...")
            
            # Auto-export to file
            output_dir = "output"
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            filename = os.path.join(output_dir, f"Chapter_{args.chapter}.md")
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"💾 Saved to file: {filename}")
            
        except Exception as e:
            print(f"❌ Error generating chapter: {e}")

    elif args.command == "list-projects":
        # Hacky direct DB access for CLI listing
        from database import get_database
        db = get_database()
        # Ensure we are not using memory if not requested (default get_database uses env)
        # But here we just want to list. 
        # Ideally we add list_projects to Manager or Storage.
        # Let's add a quick query here.
        if hasattr(db, 'conn'):
            with db.conn.cursor() as cur:
                cur.execute("SELECT project_id, title FROM projects")
                rows = cur.fetchall()
                print(f"{'ID':<35} | {'Title'}")
                print("-" * 50)
                for row in rows:
                    if isinstance(row, dict): # RealDictCursor
                        print(f"{row['project_id']:<35} | {row['title']}")
                    else: # tuple
                        print(f"{row[0]:<35} | {row[1]}")
        else:
             print("Listing not supported for InMemory (or empty)")

    elif args.command == "eval":
        from prompten.dataset import DatasetLogger
        ds = DatasetLogger()
        stats = ds.get_stats()
        print("\n📊 Student Performance Evaluation")
        print("===============================")
        print(f"Total Epochs (Chapters): {stats['count']}")
        print(f"Average Score: {stats['avg_score']:.2f} / 10")
        print("===============================")
        print(f"Dataset File: {ds.output_file}")
        
    elif args.command == "generate":
        print(f"Starting generation for '{args.title}'...")
        try:
            manager = WorkflowManager(mock=args.mock)
            
            print(f"Loading requirements from {args.input}...")
            requirements = manager.load_requirements(args.input)
            
            print("Generating Blueprint...")
            # For this prototype, we mock the blueprint step if not fully implemented or just run it
            # To make it run, we need to ensure the DB is okay
            project_id = manager.generate_blueprint(requirements, args.title)
            print(f"Blueprint generated. Project ID: {project_id}")
            
            print("Starting Student-Teacher Chapter Loop...")
            manager.run_chapter_loop(project_id)
            
            print("Generation complete!")
            
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
            
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
