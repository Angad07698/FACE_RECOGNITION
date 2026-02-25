# db.py
import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="face_user",           # Use the dedicated user
        password="Angadkadam07@",   # Your password
        database="face_db"
    )
    cursor = conn.cursor()
    print("✅ Connected to MySQL successfully!")
except mysql.connector.Error as err:
    print("❌ Error connecting to MySQL:", err)