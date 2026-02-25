"""
Utility functions for Face Recognition System
Author: Angad Kadam
"""

import cv2
import numpy as np
import pickle
import logging
import os
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)

def save_face_image(name, image, folder=None):
    """Save face image to disk"""
    if folder is None:
        folder = Config.CAPTURE_FOLDER
    
    try:
        os.makedirs(folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"{folder}/{name}_{timestamp}.jpg"
        cv2.imwrite(filename, image)
        logger.info(f"Image saved: {filename}")
        return filename
    except Exception as e:
        logger.error(f"Error saving image: {e}")
        return None

def load_encodings_from_file(filepath=None):
    """Load face encodings from backup file"""
    if filepath is None:
        filepath = Config.ENCODINGS_FILE
    
    if not os.path.exists(filepath):
        return [], []
    
    try:
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            logger.info(f"Loaded {len(data.get('names', []))} faces from backup")
            return data.get('encodings', []), data.get('names', [])
    except Exception as e:
        logger.error(f"Error loading backup: {e}")
        return [], []

def save_encodings_to_file(encodings, names, filepath=None):
    """Save face encodings to backup file"""
    if filepath is None:
        filepath = Config.ENCODINGS_FILE
    
    try:
        data = {'encodings': encodings, 'names': names}
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        logger.info(f"Saved {len(names)} encodings to backup")
        return True
    except Exception as e:
        logger.error(f"Error saving backup: {e}")
        return False

def check_lighting(frame, threshold=50):
    """Check if lighting is sufficient"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    return brightness > threshold

def draw_text_with_background(img, text, position, font_scale=0.6, 
                             text_color=(255,255,255), bg_color=(0,0,0), 
                             thickness=1, padding=5):
    """Draw text with background for better visibility"""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    x, y = position
    # Draw background rectangle
    cv2.rectangle(img, 
                 (x - padding, y - text_height - padding),
                 (x + text_width + padding, y + baseline + padding),
                 bg_color, -1)
    
    # Draw text
    cv2.putText(img, text, (x, y), font, font_scale, text_color, thickness)
    
    return img

def create_progress_bar(current, total, width=200, height=20):
    """Create a progress bar image"""
    bar = np.zeros((height, width, 3), dtype=np.uint8)
    progress = int((current / total) * width)
    
    # Draw background
    cv2.rectangle(bar, (0, 0), (width-1, height-1), (50, 50, 50), -1)
    
    # Draw progress
    if progress > 0:
        color = (0, 255, 0) if current < total else (0, 255, 255)
        cv2.rectangle(bar, (0, 0), (progress, height-1), color, -1)
    
    return bar