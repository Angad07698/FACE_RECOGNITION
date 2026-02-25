"""
View photos stored in MySQL database
"""

import mysql.connector
import cv2
import numpy as np
from config import Config
import os

def show_photo_from_db():
    try:
        # Connect to database
        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        cursor = conn.cursor()
        
        # Get all users and their photos
        cursor.execute("SELECT id, name, image_data FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("❌ No users found in database")
            return
        
        print(f"\n📸 Found {len(users)} users with photos:")
        
        for user_id, name, image_data in users:
            print(f"\n👤 {name} (ID: {user_id})")
            print(f"   Photo size: {len(image_data)} bytes")
            
            # Convert binary data to image
            try:
                # Convert bytes to numpy array
                nparr = np.frombuffer(image_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img is not None:
                    # Show image in window
                    cv2.imshow(f"Photo of {name}", img)
                    print("   ✅ Press any key to continue...")
                    cv2.waitKey(0)
                    cv2.destroyAllWindows()
                else:
                    print("   ❌ Could not decode image")
                    
            except Exception as e:
                print(f"   ❌ Error displaying photo: {e}")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as err:
        print(f"❌ MySQL Error: {err}")
    except Exception as e:
        print(f"❌ Error: {e}")

def save_photos_to_folder():
    """Save all photos to a local folder"""
    try:
        # Create output folder
        output_folder = "exported_photos"
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        
        # Connect to database
        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        cursor = conn.cursor()
        
        # Get all users
        cursor.execute("SELECT id, name, image_data FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("❌ No users found in database")
            return
        
        print(f"\n💾 Saving {len(users)} photos to '{output_folder}/' folder...")
        
        for user_id, name, image_data in users:
            # Save as JPG file
            filename = f"{output_folder}/{name}_{user_id}.jpg"
            with open(filename, 'wb') as f:
                f.write(image_data)
            print(f"   ✅ Saved: {filename}")
        
        print(f"\n📁 Photos saved to: {os.path.abspath(output_folder)}")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as err:
        print(f"❌ MySQL Error: {err}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("="*60)
    print("📸 MySQL PHOTO VIEWER")
    print("="*60)
    print("\n1. View photos in popup windows")
    print("2. Save all photos to folder")
    print("3. Check photo sizes only")
    
    choice = input("\nEnter choice (1, 2, or 3): ")
    
    if choice == "1":
        show_photo_from_db()
    elif choice == "2":
        save_photos_to_folder()
    elif choice == "3":
        try:
            conn = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, LENGTH(image_data) as size, created_at FROM users")
            users = cursor.fetchall()
            
            print(f"\n📊 Photo Storage Summary:")
            print("-" * 60)
            for user_id, name, size, created in users:
                print(f"ID: {user_id} | Name: {name} | Size: {size:,} bytes | Created: {created}")
            
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("Invalid choice")