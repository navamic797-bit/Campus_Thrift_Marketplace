"""
Test DBMS demonstration queries from database/queries.sql against MySQL
"""
import os
import sys
from dotenv import load_dotenv
import mysql.connector

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 3306))
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_NAME = os.getenv('DB_NAME', 'campus_thrift_db')

def test_queries():
    conn = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    cursor = conn.cursor(dictionary=True)
    
    queries_file = os.path.join(os.path.dirname(__file__), 'queries.sql')
    with open(queries_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split on semicolon
    statements = [stmt.strip() for stmt in content.split(';') if stmt.strip() and not stmt.strip().upper().startswith('USE ')]
    
    print(f"Testing {len(statements)} demonstration queries against '{DB_NAME}'...\n")
    success_count = 0
    for idx, stmt in enumerate(statements, 1):
        try:
            cursor.execute(stmt)
            rows = cursor.fetchall()
            print(f"Query {idx:02d}: [SUCCESS] returned {len(rows)} row(s)")
            success_count += 1
        except Exception as e:
            print(f"Query {idx:02d}: [ERROR] {e}")

    cursor.close()
    conn.close()
    print(f"\nFinished testing: {success_count}/{len(statements)} queries executed successfully.")

if __name__ == '__main__':
    test_queries()
