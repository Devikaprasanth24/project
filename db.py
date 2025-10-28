#db.py
# db.py
import psycopg2
import psycopg2.extras
import hashlib

def connect_db():
    """Connect to PostgreSQL database"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="multimanager",
            user="postgres",
            password="devika#123"
        )
        print("✅ Connected to PostgreSQL successfully!")
        return conn
    except Exception as e:
        print("❌ Failed to connect to PostgreSQL:")
        print(e)
        return None

def get_dict_cursor(db):
    """Return a dictionary cursor"""
    if db:
        return db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    return None

def hash_password(password: str) -> str:
    """Hash password with SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()
