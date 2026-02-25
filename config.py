"""
Configuration settings for Face Recognition System
Author: Angad Kadam
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

class Config:
    # ==================== DATABASE SETTINGS ====================
    DB_HOST = "localhost"
    DB_USER = "root"
    DB_PASSWORD = "Angadkadam07@"
    DB_NAME = "face_recognition_db"
    
    # ==================== CAMERA SETTINGS ====================
    CAMERA_ID = 0
    FRAME_WIDTH = 640
    FRAME_HEIGHT = 480
    FPS = 30
    FRAME_SKIP = 2
    
    # ==================== RECOGNITION SETTINGS ====================
    RECOGNITION_THRESHOLD = 0.6
    CONFIDENCE_THRESHOLD = 0.4
    MODEL = "hog"
    
    # ==================== CAPTURE SETTINGS ====================
    MULTI_CAPTURE_COUNT = 10
    MULTI_CAPTURE_DELAY = 0.5
    PRE_CAPTURE_DELAY = 3
    
    # ==================== VOICE SETTINGS ====================
    TTS_RATE = 150
    TTS_VOLUME = 1.0
    ANNOUNCE_COOLDOWN = 3
    
    # ==================== FILE PATHS ====================
    ENCODINGS_FILE = BASE_DIR / "models" / "face_encodings.pkl"
    LOG_FILE = BASE_DIR / "logs" / "face_recognition.log"
    CAPTURE_FOLDER = BASE_DIR / "captured_faces"
    MODELS_FOLDER = BASE_DIR / "models"
    
    # ==================== UI SETTINGS ====================
    WINDOW_NAME = "Smart Face Recognition System"
    # Colors (BGR format)
    KNOWN_COLOR = (0, 255, 0)       # Green
    UNKNOWN_COLOR = (0, 0, 255)      # Red
    INFO_COLOR = (255, 255, 255)     # White
    BACKGROUND_COLOR = (0, 0, 0)     # Black
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories"""
        os.makedirs(cls.CAPTURE_FOLDER, exist_ok=True)
        os.makedirs(cls.MODELS_FOLDER, exist_ok=True)
        os.makedirs(os.path.dirname(cls.LOG_FILE), exist_ok=True)

# Create directories
Config.ensure_directories()