# database_config.py - MINIMAL VERSION
import mysql.connector
from mysql.connector import Error
import hashlib
import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Your MySQL password here
    'database': 'library_db'
}


def get_db_connection():
    """Create and return a database connection"""
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        return conn
    except Error as e:
        print(f"❌ Database connection error: {e}")
        return None


def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_database_and_tables():
    """Create database and tables if they don't exist"""
    try:
        # First, try to create database
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()

        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"✅ Database '{DB_CONFIG['database']}' created/verified")

        cursor.close()
        conn.close()

        # Now connect to the specific database
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        cursor = conn.cursor()

        # Create tables
        tables = [
            """CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                role ENUM('admin', 'librarian') DEFAULT 'librarian',
                email VARCHAR(100),
                phone VARCHAR(20),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL
            )""",

            """CREATE TABLE IF NOT EXISTS books (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                author VARCHAR(255) NOT NULL,
                isbn VARCHAR(13) UNIQUE NOT NULL,
                genre VARCHAR(100),
                publication_year INT,
                publisher VARCHAR(255),
                total_copies INT DEFAULT 1,
                available_copies INT DEFAULT 1,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",

            """CREATE TABLE IF NOT EXISTS members (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone VARCHAR(20),
                address TEXT,
                member_code VARCHAR(50) UNIQUE NOT NULL,
                join_date DATE,
                status ENUM('active', 'inactive') DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",

            """CREATE TABLE IF NOT EXISTS loans (
                id INT AUTO_INCREMENT PRIMARY KEY,
                book_id INT,
                member_id INT,
                loan_date DATE,
                due_date DATE,
                return_date DATE,
                status ENUM('active', 'returned') DEFAULT 'active',
                processed_by VARCHAR(255) NOT NULL DEFAULT 'System',
                notes TEXT,
                fine_amount DECIMAL(10, 2) DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
                FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
            )"""
        ]

        for table_sql in tables:
            try:
                cursor.execute(table_sql)
            except Exception as e:
                print(f"⚠️ Error creating table: {e}")

        # Check and create admin user
        cursor.execute("SELECT id FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            hashed_password = hash_password('admin123')
            cursor.execute("""
                INSERT INTO users (username, password, full_name, role, email)
                VALUES (%s, %s, %s, %s, %s)
            """, ('admin', hashed_password, 'System Administrator', 'admin', 'admin@library.com'))
            print("✅ Admin user created")

        conn.commit()
        cursor.close()
        conn.close()

        print("✅ Database and tables created/verified successfully")
        return True

    except Error as e:
        print(f"❌ Database creation error: {e}")
        return False


if __name__ == "__main__":
    print("🔧 Database Setup Tool")
    create_database_and_tables()