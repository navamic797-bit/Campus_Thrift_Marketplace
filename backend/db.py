"""
=============================================================================
Campus Thrift Marketplace - Database Connector & Query Execution Helper
Connects to local MySQL Server using mysql-connector-python.
All credentials are dynamically loaded from environment variables (.env).
=============================================================================
"""

import os
from pathlib import Path
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Locate and load environment variables from .env in backend/ or project root
base_dir = Path(__file__).resolve().parent
load_dotenv(base_dir / '.env')
load_dotenv(base_dir.parent / '.env')

def get_db_connection():
    """
    Establishes and returns an active MySQL database connection.
    Uses dictionary cursor by default for clean JSON serialization.
    """
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'campus_thrift_db'),
            charset='utf8mb4',
            collation='utf8mb4_unicode_ci',
            autocommit=False  # Explicit transaction management
        )
        return connection
    except Error as e:
        print(f"[DBMS ERROR] Unable to connect to MySQL: {e}")
        return None

def query_db(query, args=(), one=False):
    """
    Executes a SELECT query using parameterized inputs (%s) to prevent SQL injection.
    
    :param query: SQL statement with %s placeholders
    :param args: Tuple or list of parameter values
    :param one: If True, returns only the first row as a dictionary
    :return: List of dictionaries or a single dictionary
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed. Please check MySQL server and .env settings.")
    
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, args)
        result = cursor.fetchall()
        return (result[0] if result else None) if one else result
    finally:
        cursor.close()
        conn.close()

def modify_db(query, args=(), return_id=False):
    """
    Executes an INSERT, UPDATE, or DELETE query with parameterized inputs.
    Commits changes automatically and handles rollbacks on errors.
    
    :param query: SQL statement with %s placeholders
    :param args: Tuple or list of parameter values
    :param return_id: If True, returns the generated AUTO_INCREMENT id
    :return: Inserted ID or number of affected rows
    """
    conn = get_db_connection()
    if not conn:
        raise ConnectionError("Database connection failed. Please check MySQL server and .env settings.")
    
    cursor = conn.cursor()
    try:
        cursor.execute(query, args)
        conn.commit()
        if return_id:
            return cursor.lastrowid
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

def test_connection():
    """
    Tests database connectivity and reports server metadata.
    """
    conn = get_db_connection()
    if conn and conn.is_connected():
        server_info = getattr(conn, 'server_info', None) or (conn.get_server_info() if hasattr(conn, 'get_server_info') else '8.0')
        print(f"[SUCCESS] Connected to MySQL Server version: {server_info}")
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE();")
        db_name = cursor.fetchone()[0]
        print(f"[SUCCESS] Active Database: {db_name}")
        cursor.close()
        conn.close()
        return True
    else:
        print("[FAILURE] Could not connect to MySQL. Ensure MySQL service is running and .env has the right password.")
        return False

if __name__ == '__main__':
    test_connection()
