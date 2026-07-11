import sqlite3

# Connect to the database (creates it if it doesn't exist)
conn = sqlite3.connect("civictrack.db")

cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    district TEXT,
    password TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS complaints(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,
    category TEXT,
    location TEXT,
    title TEXT,
    description TEXT,
    status TEXT DEFAULT 'Pending'
)
""")
conn.commit()
conn.close()

print("Database and users table created successfully!")