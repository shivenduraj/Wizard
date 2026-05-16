"""
====================================================
WIZARD E-Commerce - Database Connection Module
Project: Wizard AI E-Commerce
====================================================
"""
import sys
import io
# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
import mysql.connector
from mysql.connector import pooling
import os
from dotenv import load_dotenv
load_dotenv()
# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'wizard_ecommerce'),
    'charset': 'utf8mb4',
    'autocommit': True,
    'pool_name': 'wizard_pool',
    'pool_size': 5
}
# Create connection pool (without database first to allow CREATE DATABASE)
try:
    _pool_config = {k: v for k, v in DB_CONFIG.items() if k not in ('pool_name', 'pool_size', 'database')}
    _pool_config['pool_name'] = 'wizard_init'
    _pool_config['pool_size'] = 1
    _init_conn = mysql.connector.pooling.MySQLConnectionPool(**_pool_config).get_connection()
    _init_conn.cursor().execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    _init_conn.cursor().execute(f"USE {DB_CONFIG['database']}")
    _init_conn.close()
except Exception:
    pass
try:
    connection_pool = mysql.connector.pooling.MySQLConnectionPool(**DB_CONFIG)
    print("[OK] Database connection pool created!")
except Exception as e:
    print(f"[WARN] Database pool error: {e}")
    connection_pool = None
def get_db():
    """Get a database connection from the pool."""
    try:
        if connection_pool:
            return connection_pool.get_connection()
        else:
            # Fallback: direct connection without pool (for development)
            config = {k: v for k, v in DB_CONFIG.items() 
                     if k not in ('pool_name', 'pool_size')}
            return mysql.connector.connect(**config)
    except Exception as e:
        print(f"[ERR] DB Connection Error: {e}")
        return None
def execute_query(query, params=None, fetch=False, fetch_one=False):
    """
    Execute a SQL query and return results.
    
    Args:
        query: SQL query string
        params: Query parameters tuple
        fetch: If True, return all results
        fetch_one: If True, return one result
    Returns:
        Query results or affected rows count
    """
    conn = get_db()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
        elif fetch_one:
            result = cursor.fetchone()
        else:
            conn.commit()
            result = cursor.lastrowid or cursor.rowcount
        
        cursor.close()
        return result
    except Exception as e:
        print(f"[ERR] Query Error: {e}")
        return None
    finally:
        if conn and conn.is_connected():
            conn.close()
def init_db():
    """Initialize the database with schema if not exists."""
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = f.read()
        conn = get_db()
        if conn:
            cursor = conn.cursor()
            statements = [s.strip() for s in schema.split(';') if s.strip()]
            for statement in statements:
                try:
                    cursor.execute(statement)
                    conn.commit()
                except Exception as e:
                    if 'Duplicate' not in str(e) and 'already exists' not in str(e):
                        print(f"Schema: {e}")
            cursor.close()
            conn.close()
            print("[OK] Database initialized!")
    except FileNotFoundError:
        print("[WARN] Schema file not found.")
    except Exception as e:
        print(f"[ERR] DB Init Error: {e}")
