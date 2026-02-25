"""
Quick script to show user count
"""

import mysql.connector
from config import Config

try:
    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )
    cursor = conn.cursor()
    
    # Get user count
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    # Get total samples
    cursor.execute("SELECT COUNT(*) FROM face_encodings")
    sample_count = cursor.fetchone()[0]
    
    # Get all user names
    cursor.execute("SELECT name FROM users ORDER BY name")
    users = cursor.fetchall()
    
    print("\n" + "="*50)
    print("📊 USER REGISTRATION SUMMARY")
    print("="*50)
    print(f"\n✅ Total Registered Users: {user_count}")
    print(f"📸 Total Face Samples: {sample_count}")
    
    if user_count > 0:
        print(f"\n👥 Registered Users:")
        for i, (name,) in enumerate(users, 1):
            print(f"   {i}. {name}")
    else:
        print("\n❌ No users registered yet!")
    
    print("\n" + "="*50)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"Error: {e}")