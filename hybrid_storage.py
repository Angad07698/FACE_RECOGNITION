"""
Hybrid Storage System - Works with MySQL or File-based storage
Automatically detects MySQL and falls back to file storage if unavailable
Author: Angad Kadam
"""

import os
import pickle
import json
import time
from datetime import datetime
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

class HybridStorage:
    """
    Hybrid storage that works with MySQL if available,
    otherwise uses file-based storage automatically
    """
    
    def __init__(self):
        self.mysql_available = False
        self.connection = None
        self.storage_dir = BASE_DIR / "storage"
        self.encodings_file = BASE_DIR / "models" / "face_encodings.pkl"
        self.metadata_file = self.storage_dir / "metadata.json"
        
        # Create necessary directories
        os.makedirs(self.storage_dir, exist_ok=True)
        os.makedirs(BASE_DIR / "models", exist_ok=True)
        os.makedirs(BASE_DIR / "captured_faces", exist_ok=True)
        
        # Try to connect to MySQL
        self._try_mysql_connection()
        
        # Initialize file storage
        self._init_file_storage()
        
        print(f"📦 Storage Mode: {'MySQL' if self.mysql_available else 'File-based'}")
    
    def _try_mysql_connection(self):
        """Try to connect to MySQL"""
        try:
            import mysql.connector
            from mysql.connector import Error
            
            # Try to connect
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='Angadkadam07@',
                database='face_recognition_db',
                connection_timeout=5
            )
            
            if conn.is_connected():
                self.mysql_available = True
                self.connection = conn
                print("✅ MySQL connected successfully")
                
                # Ensure tables exist
                self._ensure_mysql_tables()
                
        except Exception as e:
            print(f"⚠️ MySQL not available: {e}")
            print("✅ Using file-based storage instead")
            self.mysql_available = False
    
    def _ensure_mysql_tables(self):
        """Create MySQL tables if they don't exist"""
        try:
            cursor = self.connection.cursor()
            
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
            
            self.connection.commit()
            cursor.close()
            print("✅ MySQL tables verified")
            
        except Exception as e:
            print(f"⚠️ MySQL table creation failed: {e}")
            self.mysql_available = False
    
    def _init_file_storage(self):
        """Initialize file-based storage"""
        # Load existing encodings if any
        self.file_encodings = []
        self.file_names = []
        self.file_metadata = {}
        
        # Load from pickle file
        if os.path.exists(self.encodings_file):
            try:
                with open(self.encodings_file, 'rb') as f:
                    data = pickle.load(f)
                    self.file_encodings = data.get('encodings', [])
                    self.file_names = data.get('names', [])
                print(f"✅ Loaded {len(self.file_names)} faces from file")
            except Exception as e:
                print(f"⚠️ Could not load encodings file: {e}")
        
        # Load metadata
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r') as f:
                    self.file_metadata = json.load(f)
            except:
                self.file_metadata = {}
    
    def save_face(self, name, encoding, image_path=None):
        """Save face encoding to storage (MySQL if available, else file)"""
        
        if self.mysql_available:
            # Try MySQL first
            success = self._save_to_mysql(name, encoding, image_path)
            if success:
                return True
        
        # Fallback to file storage
        return self._save_to_file(name, encoding, image_path)
    
    def _save_to_mysql(self, name, encoding, image_path):
        """Save to MySQL database"""
        try:
            cursor = self.connection.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id, total_samples FROM users WHERE name = %s", (name,))
            user = cursor.fetchone()
            
            if user:
                user_id = user[0]
                total_samples = (user[1] or 0) + 1
                cursor.execute("""
                    UPDATE users 
                    SET last_seen = CURRENT_TIMESTAMP, 
                        total_samples = %s 
                    WHERE id = %s
                """, (total_samples, user_id))
            else:
                cursor.execute("""
                    INSERT INTO users (name, last_seen, total_samples) 
                    VALUES (%s, CURRENT_TIMESTAMP, 1)
                """, (name,))
                user_id = cursor.lastrowid
            
            # Store encoding
            encoding_blob = pickle.dumps(encoding)
            cursor.execute("""
                INSERT INTO face_encodings (user_id, encoding, image_path) 
                VALUES (%s, %s, %s)
            """, (user_id, encoding_blob, image_path))
            
            self.connection.commit()
            cursor.close()
            return True
            
        except Exception as e:
            print(f"⚠️ MySQL save failed: {e}")
            return False
    
    def _save_to_file(self, name, encoding, image_path):
        """Save to file-based storage"""
        try:
            # Add to lists
            self.file_names.append(name)
            self.file_encodings.append(encoding)
            
            # Update metadata
            if name not in self.file_metadata:
                self.file_metadata[name] = {
                    'first_seen': datetime.now().isoformat(),
                    'last_seen': datetime.now().isoformat(),
                    'visit_count': 1,
                    'total_samples': 1,
                    'images': []
                }
            else:
                self.file_metadata[name]['last_seen'] = datetime.now().isoformat()
                self.file_metadata[name]['visit_count'] += 1
                self.file_metadata[name]['total_samples'] += 1
            
            # Add image path if provided
            if image_path:
                self.file_metadata[name]['images'].append({
                    'path': image_path,
                    'timestamp': datetime.now().isoformat()
                })
            
            # Save encodings
            data = {
                'encodings': self.file_encodings,
                'names': self.file_names
            }
            with open(self.encodings_file, 'wb') as f:
                pickle.dump(data, f)
            
            # Save metadata
            with open(self.metadata_file, 'w') as f:
                json.dump(self.file_metadata, f, indent=2)
            
            return True
            
        except Exception as e:
            print(f"❌ File save failed: {e}")
            return False
    
    def load_all_faces(self):
        """Load all faces from available storage"""
        if self.mysql_available:
            mysql_faces = self._load_from_mysql()
            if mysql_faces:
                return mysql_faces
        
        # Fallback to file storage
        return self.file_encodings, self.file_names
    
    def _load_from_mysql(self):
        """Load faces from MySQL"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT u.name, fe.encoding 
                FROM users u 
                JOIN face_encodings fe ON u.id = fe.user_id
            """)
            
            results = cursor.fetchall()
            cursor.close()
            
            encodings = []
            names = []
            for row in results:
                names.append(row['name'])
                encodings.append(pickle.loads(row['encoding']))
            
            return encodings, names
            
        except Exception as e:
            print(f"⚠️ MySQL load failed: {e}")
            return None, None
    
    def get_statistics(self):
        """Get storage statistics"""
        stats = {
            'storage_mode': 'MySQL' if self.mysql_available else 'File',
            'total_faces': len(self.file_names),
            'unique_users': len(set(self.file_names)),
            'storage_location': str(self.encodings_file) if not self.mysql_available else 'MySQL Database'
        }
        
        if self.mysql_available:
            try:
                cursor = self.connection.cursor()
                cursor.execute("SELECT COUNT(*) FROM users")
                stats['mysql_users'] = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM face_encodings")
                stats['mysql_encodings'] = cursor.fetchone()[0]
                cursor.close()
            except:
                pass
        
        return stats
    
    def close(self):
        """Close connections"""
        if self.connection:
            self.connection.close()
            print("✅ MySQL connection closed")

# ==================== SIMPLE FACE CAPTURE USING HYBRID STORAGE ====================

def quick_capture_with_storage():
    """Simple face capture using hybrid storage"""
    
    print("\n" + "="*50)
    print("📸 QUICK FACE CAPTURE WITH HYBRID STORAGE")
    print("="*50)
    
    # Initialize storage
    storage = HybridStorage()
    
    # Get user input
    name = input("\nEnter person's name: ").strip()
    if not name:
        print("❌ Name required")
        return
    
    num_photos = input("Number of photos to capture (default 5): ").strip()
    num_photos = int(num_photos) if num_photos.isdigit() else 5
    
    print(f"\n📷 Capturing {num_photos} photos of {name}")
    print("Press SPACE to capture, ESC to quit")
    
    # Initialize camera
    import cv2
    import face_recognition
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Cannot open camera")
        return
    
    captured = 0
    photos = []
    
    while captured < num_photos:
        ret, frame = cap.read()
        if not ret:
            continue
        
        # Show frame
        display = frame.copy()
        cv2.putText(display, f"Name: {name}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(display, f"Captured: {captured}/{num_photos}", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(display, "SPACE to capture, ESC to quit", (10, 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow("Capture", display)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        elif key == 32:  # SPACE
            # Detect face
            face_locations = face_recognition.face_locations(frame)
            if len(face_locations) == 1:
                # Get encoding
                face_encodings = face_recognition.face_encodings(frame, face_locations)
                if face_encodings:
                    # Save image
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    img_path = f"captured_faces/{name}_{timestamp}.jpg"
                    cv2.imwrite(img_path, frame)
                    
                    # Save to storage
                    if storage.save_face(name, face_encodings[0], img_path):
                        captured += 1
                        print(f"  ✅ Captured {captured}/{num_photos}")
                        photos.append(img_path)
            else:
                print("  ⚠ No face detected")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n📊 Statistics:")
    stats = storage.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    storage.close()
    return photos

if __name__ == "__main__":
    quick_capture_with_storage()