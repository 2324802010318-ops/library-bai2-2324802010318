import os
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"), cursor_factory=RealDictCursor)

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS books (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            code VARCHAR(30) DEFAULT '',
            title VARCHAR(200) NOT NULL,
            author VARCHAR(150) NOT NULL,
            category VARCHAR(80) DEFAULT 'Công nghệ thông tin',
            pub_year INTEGER DEFAULT 2024,
            status VARCHAR(30) DEFAULT 'Còn trong kho'
        );
        ALTER TABLE books ADD COLUMN IF NOT EXISTS code VARCHAR(30) DEFAULT '';
        ALTER TABLE books ADD COLUMN IF NOT EXISTS category VARCHAR(80) DEFAULT 'Công nghệ thông tin';
        ALTER TABLE books ADD COLUMN IF NOT EXISTS pub_year INTEGER DEFAULT 2024;
    """)
    conn.commit()
    cur.close()
    conn.close()
