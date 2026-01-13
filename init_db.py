#!/usr/bin/env python3
"""
Database initialization script for Prompten
"""
import os
import sys
import psycopg2
from pathlib import Path

def init_database():
    """Initialize the database with schema"""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("Error: DATABASE_URL environment variable not set")
        print("Example: DATABASE_URL=postgresql://user:pass@localhost/prompten_db")
        sys.exit(1)

    schema_file = Path(__file__).parent / "schema_postgres.sql"

    if not schema_file.exists():
        print(f"Error: Schema file not found: {schema_file}")
        sys.exit(1)

    try:
        # Connect to database
        conn = psycopg2.connect(database_url)
        conn.autocommit = True

        # Read and execute schema
        with open(schema_file, 'r') as f:
            schema_sql = f.read()

        cursor = conn.cursor()
        try:
            cursor.execute(schema_sql)
            print("✅ Database initialized successfully!")

            # Verify tables were created
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """)

            tables = [row[0] for row in cursor.fetchall()]
            print(f"Created tables: {', '.join(tables)}")
        finally:
            cursor.close()

    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    init_database()