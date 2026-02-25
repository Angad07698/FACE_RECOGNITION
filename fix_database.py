"""
Database Fix Script - Add missing columns
Run this once to fix your database
"""

import mysql.connector
from mysql.connector import Error

def fix_database():
    """Add missing columns to database tables"""
    
    print("🔧 Fixing Database Schema...")
    print("=" * 50)
    
    try:
        # Connect to MySQL
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Angadkadam07@',
            database='face_recognition_db'
        )
        
        cursor = conn.cursor()
        
        # Check and fix users table
        print("\n📁 Checking users table...")
        
        # Check if total_samples column exists
        cursor.execute("SHOW COLUMNS FROM users LIKE 'total_samples'")
        if not cursor.fetchone():
            print("  ➕ Adding total_samples column...")
            cursor.execute("ALTER TABLE users ADD COLUMN total_samples INT DEFAULT 0")
            print("  ✅ Added total_samples column")
        else:
            print("  ✅ total_samples column exists")
        
        # Check and fix face_encodings table
        print("\n📁 Checking face_encodings table...")
        
        # Check if image_path column exists
        cursor.execute("SHOW COLUMNS FROM face_encodings LIKE 'image_path'")
        if not cursor.fetchone():
            print("  ➕ Adding image_path column...")
            cursor.execute("ALTER TABLE face_encodings ADD COLUMN image_path VARCHAR(255)")
            print("  ✅ Added image_path column")
        else:
            print("  ✅ image_path column exists")
        
        # Commit changes
        conn.commit()
        
        # Show table structure
        print("\n📊 Updated table structure:")
        print("-" * 40)
        
        cursor.execute("DESCRIBE users")
        users_cols = cursor.fetchall()
        print("\nusers table:")
        for col in users_cols:
            print(f"  • {col[0]} - {col[1]}")
        
        cursor.execute("DESCRIBE face_encodings")
        face_cols = cursor.fetchall()
        print("\nface_encodings table:")
        for col in face_cols:
            print(f"  • {col[0]} - {col[1]}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 50)
        print("✅ Database fix completed successfully!")
        print("You can now run your face capture again.")
        
    except Error as e:
        print(f"\n❌ Database error: {e}")
        
        # Try to create tables if they don't exist
        if "Unknown database" in str(e):
            print("\n🔄 Database doesn't exist. Creating new database...")
            try:
                # Connect without database
                conn = mysql.connector.connect(
                    host='localhost',
                    user='root',
                    password='Angadkadam07@'
                )
                cursor = conn.cursor()
                
                # Create database
                cursor.execute("CREATE DATABASE IF NOT EXISTS face_recognition_db")
                cursor.execute("USE face_recognition_db")
                
                # Create users table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100) NOT NULL UNIQUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_seen TIMESTAMP NULL,
                        visit_count INT DEFAULT 0,
                        total_samples INT DEFAULT 0
                    )
                """)
                
                # Create face_encodings table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS face_encodings (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        encoding BLOB NOT NULL,
                        image_path VARCHAR(255),
                        captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                    )
                """)
                
                conn.commit()
                cursor.close()
                conn.close()
                print("✅ Database created successfully!")
                
            except Error as e2:
                print(f"❌ Failed to create database: {e2}")

if __name__ == "__main__":
    fix_database()
    input("\nPress Enter to exit...")