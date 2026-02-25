"""
MySQL Database Manager for Face Recognition System
Author: Angad Kadam
"""

import mysql.connector
from mysql.connector import Error
import pickle
import logging
from config import Config
from voice_assistant import VoiceAssistant

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Handles all database operations"""
    
    def __init__(self, voice_assistant=None):
        self.voice = voice_assistant or VoiceAssistant()
        self.connection = None
        self.connect()
        
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )
            if self.connection.is_connected():
                logger.info("Connected to MySQL database")
                self.create_tables()
                return True
        except Error as e:
            logger.error(f"Database connection error: {e}")
            if self.voice:
                self.voice.speak("db_error", error=str(e))
            return False
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        try:
            cursor = self.connection.cursor()
            
            # Create database if not exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
            cursor.execute(f"USE {Config.DB_NAME}")
            
            # Drop existing tables if they have wrong schema (optional - be careful!)
            # cursor.execute("DROP TABLE IF EXISTS face_encodings")
            # cursor.execute("DROP TABLE IF EXISTS users")
            
            # Create users table with correct schema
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
            logger.info("Database tables created/verified")
            
            # Verify columns exist
            self._verify_columns()
            
        except Error as e:
            logger.error(f"Table creation error: {e}")
            if self.voice:
                self.voice.speak("db_error", error=str(e))
    
    def _verify_columns(self):
        """Verify that all required columns exist"""
        try:
            cursor = self.connection.cursor()
            
            # Check if total_samples column exists
            cursor.execute("SHOW COLUMNS FROM users LIKE 'total_samples'")
            if not cursor.fetchone():
                logger.info("Adding missing 'total_samples' column")
                cursor.execute("ALTER TABLE users ADD COLUMN total_samples INT DEFAULT 0")
            
            cursor.close()
            self.connection.commit()
        except Error as e:
            logger.error(f"Column verification error: {e}")
    
    def add_face_encoding(self, name, encoding, image_path=None):
        """Add a face encoding for a user"""
        try:
            cursor = self.connection.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id, total_samples FROM users WHERE name = %s", (name,))
            user = cursor.fetchone()
            
            if user:
                user_id = user[0]
                total_samples = (user[1] or 0) + 1
                # Update existing user
                cursor.execute("""
                    UPDATE users 
                    SET last_seen = CURRENT_TIMESTAMP, 
                        total_samples = %s 
                    WHERE id = %s
                """, (total_samples, user_id))
            else:
                # Insert new user
                cursor.execute("""
                    INSERT INTO users (name, last_seen, total_samples) 
                    VALUES (%s, CURRENT_TIMESTAMP, 1)
                """, (name,))
                user_id = cursor.lastrowid
            
            # Store encoding as BLOB
            encoding_blob = pickle.dumps(encoding)
            cursor.execute("""
                INSERT INTO face_encodings (user_id, encoding, image_path) 
                VALUES (%s, %s, %s)
            """, (user_id, encoding_blob, image_path))
            
            self.connection.commit()
            cursor.close()
            
            logger.info(f"Encoding added for {name}")
            return True
            
        except Error as e:
            logger.error(f"Error adding encoding: {e}")
            return False
    
    def load_all_faces(self):
        """Load all faces from database"""
        known_encodings = []
        known_names = []
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT u.name, fe.encoding 
                FROM users u 
                JOIN face_encodings fe ON u.id = fe.user_id
            """)
            
            results = cursor.fetchall()
            
            for row in results:
                name = row['name']
                encoding = pickle.loads(row['encoding'])
                known_encodings.append(encoding)
                known_names.append(name)
            
            cursor.close()
            
            if len(known_names) == 0:
                if self.voice:
                    self.voice.speak("db_empty")
            else:
                logger.info(f"Loaded {len(known_names)} face encodings")
                if self.voice:
                    self.voice.speak("db_connected")
                
        except Error as e:
            logger.error(f"Error loading faces: {e}")
            if self.voice:
                self.voice.speak("db_error", error=str(e))
        
        return known_encodings, known_names
    
    def update_last_seen(self, name):
        """Update last seen timestamp for a user"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE users 
                SET last_seen = CURRENT_TIMESTAMP, 
                    visit_count = visit_count + 1 
                WHERE name = %s
            """, (name,))
            self.connection.commit()
            cursor.close()
        except Error as e:
            logger.error(f"Error updating last_seen: {e}")
    
    def get_user_stats(self):
        """Get user statistics"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT name, visit_count, total_samples, last_seen 
                FROM users 
                ORDER BY visit_count DESC
            """)
            stats = cursor.fetchall()
            cursor.close()
            return stats
        except Error as e:
            logger.error(f"Error getting stats: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Database connection closed")