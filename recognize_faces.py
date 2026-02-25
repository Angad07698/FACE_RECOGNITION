"""
Real-time Face Recognition Module - PROFESSIONAL VERSION
Author: Angad Kadam
Features:
- Real-time face recognition
- Voice announcements
- Statistics tracking with registered users counter
- Professional error handling
"""

import cv2
import face_recognition
import numpy as np
import time
import logging
import pickle
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# Add project to path
import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# Import project modules
from config import Config
from face_db import DatabaseManager
from voice_assistant import VoiceAssistant
from utils import draw_text_with_background, check_lighting, load_encodings_from_file

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FaceRecognizer:
    """Professional face recognition system"""
    
    def __init__(self):
        self.voice = VoiceAssistant()
        self.db = DatabaseManager(self.voice)
        self.camera = None
        self.known_encodings = []
        self.known_names = []
        self.current_names = set()
        self.frame_count = 0
        self.running = False
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.recognition_history = defaultdict(int)
        self.start_time = time.time()
        
        # Load known faces
        self.load_known_faces()
        
    def load_known_faces(self):
        """Load known faces from all sources"""
        logger.info("Loading known faces...")
        
        # Try database first
        db_encodings, db_names = self.db.load_all_faces()
        
        # Then try backup file
        file_encodings, file_names = load_encodings_from_file()
        
        # Merge (database takes precedence)
        self.known_encodings = list(db_encodings)
        self.known_names = list(db_names)
        
        # Add any missing from backup
        for name, encoding in zip(file_names, file_encodings):
            if name not in self.known_names:
                self.known_names.append(name)
                self.known_encodings.append(encoding)
        
        logger.info(f"Total known faces: {len(self.known_names)}")
        
        # Show unique people
        unique_people = set(self.known_names)
        logger.info(f"Unique people: {len(unique_people)}")
        for person in unique_people:
            count = self.known_names.count(person)
            logger.info(f"  - {person}: {count} samples")
        
        if len(self.known_names) == 0:
            self.voice.speak("db_empty")
        else:
            self.voice.speak("db_connected")
    
    def initialize_camera(self):
        """Initialize camera with professional settings"""
        self.voice.speak("startup")
        
        try:
            # Try multiple camera indices
            camera_indices = [Config.CAMERA_ID, 0, 1, 2]
            
            for cam_id in camera_indices:
                logger.info(f"Trying camera index: {cam_id}")
                self.camera = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)
                
                if self.camera.isOpened():
                    ret, frame = self.camera.read()
                    if ret and frame is not None:
                        logger.info(f"Successfully opened camera {cam_id}")
                        break
                    else:
                        self.camera.release()
                        self.camera = None
            
            if not self.camera or not self.camera.isOpened():
                self.voice.speak("camera_error")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, Config.FRAME_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.FRAME_HEIGHT)
            self.camera.set(cv2.CAP_PROP_FPS, Config.FPS)
            self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            self.voice.speak("camera_opened")
            self.voice.speak("ready")
            return True
            
        except Exception as e:
            logger.error(f"Camera initialization error: {e}")
            self.voice.speak("camera_error")
            return False
    
    def process_frame(self, frame):
        """Process frame for face recognition with optimizations"""
        # Make a copy of the frame to draw on
        display_frame = frame.copy()
        
        # Create small frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
        
        # Handle no faces
        if len(face_locations) == 0:
            if self.frame_count % 30 == 0:
                self.voice.speak_with_cooldown("system", "no_face_detected")
            # Draw status bar even when no faces
            display_frame = self.draw_status_bar(display_frame, 0, [])
            return display_frame, []
        
        # Handle multiple faces
        if len(face_locations) > 1:
            if self.frame_count % 30 == 0:
                self.voice.speak_with_cooldown("system", "multiple_faces_detected")
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        recognized_names = []
        current_frame_names = set()
        
        for face_encoding in face_encodings:
            name = "Unknown"
            
            if self.known_encodings:
                # Compare with known faces
                distances = face_recognition.face_distance(self.known_encodings, face_encoding)
                
                if len(distances) > 0:
                    best_match_index = np.argmin(distances)
                    best_distance = distances[best_match_index]
                    
                    # Check if match is good enough
                    if best_distance < Config.RECOGNITION_THRESHOLD:
                        name = self.known_names[best_match_index]
                        confidence = 1 - best_distance
                        
                        # Track recognition
                        self.recognition_history[name] += 1
                        current_frame_names.add(name)
                        
                        # Voice announcements
                        if name not in self.current_names:
                            self.voice.speak("recognized_once", name=name)
                            self.db.update_last_seen(name)
                        else:
                            # FIXED: Properly pass parameters to speak_with_cooldown
                            self.voice.speak_with_cooldown(
                                key=name, 
                                phrase_key="recognized_repeat", 
                                name=name
                            )
                        
                        if confidence > 0.7:
                            logger.debug(f"High confidence match: {name} ({confidence:.2f})")
                    else:
                        # Unknown face
                        if self.frame_count % 30 == 0:
                            self.voice.speak_with_cooldown("system", "unknown_face")
            
            recognized_names.append(name)
        
        # Update current names
        self.current_names = current_frame_names
        
        # ALWAYS draw results - THIS IS CRITICAL
        display_frame = self.draw_results(display_frame, face_locations, recognized_names)
        
        return display_frame, recognized_names
    
    def draw_results(self, frame, face_locations, names):
        """Draw professional bounding boxes and labels with registered users counter"""
        scale = 4
        
        # Draw faces first
        for (top, right, bottom, left), name in zip(face_locations, names):
            # Scale coordinates back
            top = int(top * scale)
            right = int(right * scale)
            bottom = int(bottom * scale)
            left = int(left * scale)
            
            # Choose color based on recognition
            if name == "Unknown":
                color = (0, 0, 255)  # Bright RED
                label = "UNKNOWN"
            else:
                color = (0, 255, 0)  # Bright GREEN
                label = name.upper()
            
            # Draw VERY THICK bounding box (6 pixels)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 6)
            
            # Add a second thin box for style
            cv2.rectangle(frame, (left+2, top+2), (right-2, bottom-2), (255, 255, 255), 1)
            
            # Calculate text size
            (text_width, text_height), baseline = cv2.getTextSize(
                label, self.font, 0.9, 2
            )
            
            # Draw filled rectangle for text background ABOVE the box
            cv2.rectangle(
                frame,
                (left, top - text_height - 20),
                (left + text_width + 20, top - 5),
                color,
                -1
            )
            
            # Add white border around text background
            cv2.rectangle(
                frame,
                (left, top - text_height - 20),
                (left + text_width + 20, top - 5),
                (255, 255, 255),
                1
            )
            
            # Draw text in WHITE with black shadow for visibility
            cv2.putText(
                frame,
                label,
                (left + 12, top - 12),
                self.font,
                0.9,
                (0, 0, 0),  # Black shadow
                3
            )
            cv2.putText(
                frame,
                label,
                (left + 10, top - 10),
                self.font,
                0.9,
                (255, 255, 255),  # White text
                2
            )
            
            # Add confidence indicator for known faces
            if name != "Unknown":
                # Draw pulsing circle (green)
                cv2.circle(frame, (left + 30, top - 30), 10, (0, 255, 0), -1)
                cv2.circle(frame, (left + 30, top - 30), 10, (255, 255, 255), 2)
        
        # ===== REGISTERED USERS COUNTER PANEL =====
        h, w = frame.shape[:2]
        
        # Draw panel on right side
        panel_x = w - 280
        panel_y = 80
        panel_width = 260
        panel_height = 180
        
        # Semi-transparent panel
        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), (panel_x + panel_width, panel_y + panel_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Panel border
        cv2.rectangle(frame, (panel_x, panel_y), (panel_x + panel_width, panel_y + panel_height), (255, 255, 255), 2)
        
        # Title
        cv2.putText(frame, "📊 REGISTERED USERS", (panel_x + 20, panel_y + 30), 
                    self.font, 0.6, (255, 255, 255), 2)
        
        # Total count
        total_users = len(set(self.known_names))
        total_samples = len(self.known_names)
        
        cv2.putText(frame, f"Total: {total_users}", (panel_x + 30, panel_y + 65), 
                    self.font, 0.8, (0, 255, 255), 2)
        
        cv2.putText(frame, f"Samples: {total_samples}", (panel_x + 30, panel_y + 95), 
                    self.font, 0.6, (200, 200, 200), 1)
        
        # List all registered users
        y_offset = panel_y + 125
        unique_names = sorted(set(self.known_names))
        
        for i, name in enumerate(unique_names[:4]):  # Show first 4 names
            count = self.known_names.count(name)
            # Add checkmark if currently recognized
            check = "✓" if name in self.current_names else " "
            cv2.putText(frame, f"{check} {name} ({count})", 
                       (panel_x + 20, y_offset + i*23), 
                       self.font, 0.45, (100, 255, 100) if name in self.current_names else (200, 200, 200), 1)
        
        # If more than 4 users
        if len(unique_names) > 4:
            cv2.putText(frame, f"... and {len(unique_names)-4} more", 
                       (panel_x + 20, y_offset + 100), 
                       self.font, 0.45, (200, 200, 200), 1)
        
        # Draw status bar at top (simplified since we have panel)
        frame = self.draw_status_bar(frame, len(face_locations), names)
        
        return frame
    
    def draw_status_bar(self, frame, num_faces, names):
        """Draw status bar at the top"""
        # Draw semi-transparent black bar
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 70), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Status text
        uptime = int(time.time() - self.start_time)
        
        # Count known faces in current frame
        known_in_frame = sum(1 for name in names if name != "Unknown")
        
        status_text = f"FACES: {num_faces} (KNOWN: {known_in_frame}) | UPTIME: {uptime}s"
        cv2.putText(
            frame,
            status_text,
            (20, 25),
            self.font,
            0.6,
            (255, 255, 255),
            2
        )
        
        # Current recognized names
        if names:
            names_text = "NOW: " + ", ".join(set(n for n in names if n != "Unknown"))
            cv2.putText(
                frame,
                names_text[:50],  # Limit length
                (20, 50),
                self.font,
                0.5,
                (0, 255, 0) if names_text != "NOW: " else (0, 0, 255),
                1
            )
        
        # Instructions (moved to bottom)
        h = frame.shape[0]
        cv2.putText(
            frame,
            "Q:Quit | S:Stats | R:Reload",
            (20, h - 20),
            self.font,
            0.5,
            (200, 200, 200),
            1
        )
        
        return frame
    
    def show_statistics(self):
        """Display professional statistics with detailed user information"""
        print("\n" + "="*60)
        print("📊 RECOGNITION STATISTICS")
        print("="*60)
        
        # System stats
        print(f"\n🖥️ SYSTEM:")
        print(f"  • Uptime: {int(time.time() - self.start_time)} seconds")
        print(f"  • Frames processed: {self.frame_count}")
        
        # ===== REGISTERED USERS COUNT =====
        unique_names = set(self.known_names)
        total_users = len(unique_names)
        total_samples = len(self.known_names)
        
        print(f"\n👥 REGISTERED USERS:")
        print(f"  • Total unique people: {total_users}")
        print(f"  • Total face samples: {total_samples}")
        if total_users > 0:
            print(f"  • Average samples per person: {total_samples/total_users:.1f}")
        else:
            print("  • No users registered")
        
        # List all registered users with details
        if unique_names:
            print(f"\n📋 REGISTERED USERS LIST:")
            print("-" * 60)
            print(f"  #  {'NAME':<15} {'SAMPLES':<10} {'RECOGNITIONS':<15} {'STATUS'}")
            print("-" * 60)
            
            for i, name in enumerate(sorted(unique_names), 1):
                samples = self.known_names.count(name)
                recognitions = self.recognition_history.get(name, 0)
                status = "✓ ACTIVE" if name in self.current_names else "   -"
                print(f"  {i:2d}. {name:<15} {samples:3d}         {recognitions:4d} times      {status}")
        
        # Recognition stats
        if self.recognition_history:
            print(f"\n🔥 TODAY'S RECOGNITIONS:")
            # Sort by count (highest first)
            for name, count in sorted(self.recognition_history.items(), key=lambda x: x[1], reverse=True):
                print(f"  • {name}: {count} times")
        
        # Database stats
        try:
            db_stats = self.db.get_user_stats()
            if db_stats:
                print(f"\n📁 DATABASE DETAILS:")
                for stat in db_stats:
                    last_seen = stat['last_seen'] or 'Never'
                    if last_seen != 'Never':
                        last_seen = str(last_seen)[:19]
                    print(f"  • {stat['name']}: {stat['visit_count']} visits, {stat['total_samples']} samples, Last: {last_seen}")
        except:
            print("\n📁 DATABASE STATS: Unable to fetch")
        
        print("\n" + "="*60)
    
    def run(self):
        """Main recognition loop"""
        if not self.initialize_camera():
            return
        
        self.running = True
        fps_counter = 0
        fps_time = time.time()
        
        logger.info("Recognition started - Press 'q' to quit, 's' for stats")
        print("\n🎯 Recognition is running... Look at the camera!")
        print("   Green boxes = Known faces | Red boxes = Unknown faces")
        print(f"   Registered users: {len(set(self.known_names))}")
        
        # Create window
        cv2.namedWindow(Config.WINDOW_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(Config.WINDOW_NAME, Config.FRAME_WIDTH, Config.FRAME_HEIGHT)
        
        while self.running:
            # Read frame
            ret, frame = self.camera.read()
            if not ret:
                logger.error("Failed to grab frame")
                self.voice.speak("frame_read_error")
                break
            
            self.frame_count += 1
            
            # Calculate FPS
            fps_counter += 1
            if time.time() - fps_time >= 1.0:
                fps_counter = 0
                fps_time = time.time()
            
            # Check lighting
            if self.frame_count % 30 == 0 and not check_lighting(frame):
                self.voice.speak_with_cooldown("system", "low_light")
            
            # Process EVERY frame for drawing (not skipping)
            try:
                frame, names = self.process_frame(frame)
            except Exception as e:
                logger.error(f"Frame processing error: {e}")
                # Still draw something on error
                frame = self.draw_status_bar(frame, 0, [])
            
            # Display frame - ALWAYS show
            cv2.imshow(Config.WINDOW_NAME, frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                logger.info("User requested quit")
                break
            elif key == ord('s'):
                self.show_statistics()
            elif key == ord('r'):
                logger.info("Reloading faces...")
                self.load_known_faces()
        
        self.cleanup()
    
    def cleanup(self):
        """Professional cleanup"""
        logger.info("Shutting down recognition system...")
        self.voice.speak("shutting_down")
        
        # Show final statistics
        self.show_statistics()
        
        # Release resources
        if self.camera:
            self.camera.release()
        cv2.destroyAllWindows()
        
        # Close database connection
        self.db.close()
        
        # Shutdown voice
        self.voice.shutdown()
        
        logger.info("Recognition system shutdown complete")

def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("PROFESSIONAL FACE RECOGNITION SYSTEM")
    print("="*60)
    print("\nInitializing...")
    
    # Create and run recognizer
    recognizer = FaceRecognizer()
    
    try:
        recognizer.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        recognizer.cleanup()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\nFatal error: {e}")
        recognizer.cleanup()

if __name__ == "__main__":
    main()