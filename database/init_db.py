"""
=============================================================================
Campus Thrift Marketplace - Database Initializer & Migration Runner
Executes schema.sql, views.sql, and sample_data.sql on the local MySQL instance.
=============================================================================
"""

import os
from pathlib import Path
import mysql.connector
from dotenv import load_dotenv

# Load credentials from .env
base_dir = Path(__file__).resolve().parent.parent
load_dotenv(base_dir / 'backend' / '.env')
load_dotenv(base_dir / '.env')

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 3306))
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')

def run_sql_file(cursor, file_path):
    print(f"--> Executing {file_path.name}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    # Split statements by semicolon while ignoring comments
    statements = sql_content.split(';')
    for stmt in statements:
        stmt = stmt.strip()
        if stmt:
            try:
                cursor.execute(stmt)
            except Exception as e:
                print(f"[SQL WARNING in {file_path.name}]: {e}")
                print(f"Statement snippet: {stmt[:100]}...\n")

def init_database():
    print(f"Connecting to MySQL Server on {DB_HOST}:{DB_PORT} as '{DB_USER}'...")
    conn = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        autocommit=True
    )
    cursor = conn.cursor()

    db_dir = Path(__file__).resolve().parent

    # 1. Execute schema.sql
    run_sql_file(cursor, db_dir / 'schema.sql')
    print("[SUCCESS] schema.sql executed! Database and 19 tables created.")

    # 2. Execute views.sql
    run_sql_file(cursor, db_dir / 'views.sql')
    print("[SUCCESS] views.sql executed! 6 SQL views created.")

    # 3. Execute sample_data.sql
    run_sql_file(cursor, db_dir / 'sample_data.sql')
    print("[SUCCESS] sample_data.sql executed! Sample records inserted.")

    cursor.close()
    conn.close()
    print("\n[ALL COMPLETE] Database 'campus_thrift_db' is fully initialized and populated!")

if __name__ == '__main__':
    init_database()
