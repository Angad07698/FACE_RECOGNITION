"""
Face Capture Module - Single and Multi-mode capture
Author: Angad Kadam
"""

import cv2
import face_recognition
import time
import logging
import os
import sys

# Add the project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from face_db import DatabaseManager
from voice_assistant import VoiceAssistant
from utils import save_face_image, check_lighting, draw_text_with_background
import numpy as np

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FaceCapture:
    """Handles face capture operations"""
    
    def __init__(self, camera_id=0):
        self.camera_id = camera_id
        self.voice = VoiceAssistant()
        self.db = DatabaseManager(self.voice)
        self.camera = None
        self.running = False
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        
    def initialize_camera(self):
        """Initialize camera for capture"""
        try:
            # Try multiple camera indices if specified camera doesn't work
            camera_indices = [self.camera_id, 0, 1, 2]
            
            for cam_id in camera_indices:
                logger.info(f"Trying camera index: {cam_id}")
                self.camera = cv2.VideoCapture(cam_id)
                if self.camera.isOpened():
                    # Test if we can read a frame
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
            
            logger.info("Camera initialized for capture")
            return True
            
        except Exception as e:
            logger.error(f"Camera initialization error: {e}")
            self.voice.speak("camera_error")
            return False
    
    def capture_single_face(self, name):
        """Capture a single face and save to database"""
        if not self.initialize_camera():
            return False
        
        self.voice.speak("single_capture_mode")
        print(f"\n📸 Capturing single face for: {name}")
        print("Press 'c' to capture, 'q' to quit")
        
        captured = False
        frame_count = 0
        
        while not captured:
            ret, frame = self.camera.read()
            if not ret:
                self.voice.speak("frame_read_error")
                continue
            
            frame_count += 1
            
            # Check lighting
            if not check_lighting(frame) and frame_count % 30 == 0:
                self.voice.speak("low_light")
            
            # Detect faces
            face_locations = face_recognition.face_locations(frame)
            
            # Draw rectangles around faces
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Show info
            cv2.putText(frame, f"Capturing: {name}", (10, 30), 
                       self.font, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Faces detected: {len(face_locations)}", (10, 70),
                       self.font, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'c' to capture, 'q' to quit", (10, 110),
                       self.font, 0.5, (255, 255, 255), 1)
            
            cv2.imshow("Face Capture - Single Mode", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('c'):
                if len(face_locations) != 1:
                    self.voice.speak("multiple_faces_detected" if len(face_locations) > 1 else "no_face_detected")
                    continue
                
                # Get face encoding
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                
                if face_encodings:
                    # Save image
                    image_path = save_face_image(name, frame)
                    
                    # Save to database
                    if self.db.add_face_encoding(name, face_encodings[0], image_path):
                        self.voice.speak("save_success", name=name)
                        print(f"✅ Face captured successfully for {name}")
                        captured = True
                    else:
                        self.voice.speak("save_failed", error="Database error")
            
            elif key == ord('q'):
                print("❌ Capture cancelled")
                break
        
        self.cleanup()
        return captured
    
    def capture_multiple_faces(self, name, num_images=Config.MULTI_CAPTURE_COUNT):
        """Capture multiple faces for better recognition"""
        if not self.initialize_camera():
            return False
        
        self.voice.speak("multi_capture_mode")
        self.voice.speak("prepare_for_capture")
        
        print(f"\n📸 Capturing {num_images} faces for: {name}")
        
        # Countdown
        for i in range(Config.PRE_CAPTURE_DELAY, 0, -1):
            print(f"Get ready... {i}")
            self.voice.speak("capture_countdown", seconds=str(i))
            time.sleep(1)
        
        captured_count = 0
        failed_attempts = 0
        max_failed_attempts = 30
        
        print("\n🎯 Capturing... Change pose slightly between shots")
        
        while captured_count < num_images and failed_attempts < max_failed_attempts:
            ret, frame = self.camera.read()
            if not ret:
                self.voice.speak("frame_read_error")
                failed_attempts += 1
                continue
            
            # Detect faces
            face_locations = face_recognition.face_locations(frame)
            
            # Check for valid face
            if len(face_locations) != 1:
                status = "multiple_faces_detected" if len(face_locations) > 1 else "no_face_detected"
                if failed_attempts % 5 == 0:
                    self.voice.speak_with_cooldown("system", status)
                failed_attempts += 1
                
                # Show message
                cv2.putText(frame, "Please ensure one face visible", (10, 150),
                           self.font, 0.6, (0, 0, 255), 2)
            else:
                # Get face encoding
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                
                if face_encodings:
                    # Save image
                    image_path = save_face_image(name, frame)
                    
                    # Save to database
                    if self.db.add_face_encoding(name, face_encodings[0], image_path):
                        captured_count += 1
                        failed_attempts = 0
                        
                        # Show progress
                        print(f"✅ Captured {captured_count}/{num_images}")
                        
                        # Voice progress at milestones
                        if captured_count in [1, 5, 10]:
                            self.voice.speak("capture_progress", count=captured_count)
            
            # Display frame with info
            cv2.putText(frame, f"Capturing: {name}", (10, 30),
                       self.font, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Progress: {captured_count}/{num_images}", (10, 70),
                       self.font, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit", (10, 110),
                       self.font, 0.5, (255, 255, 255), 1)
            
            # Draw progress bar
            if captured_count > 0:
                bar_width = 200
                bar_height = 20
                progress = int((captured_count / num_images) * bar_width)
                cv2.rectangle(frame, (10, 140), (10 + bar_width, 140 + bar_height), (50, 50, 50), -1)
                cv2.rectangle(frame, (10, 140), (10 + progress, 140 + bar_height), (0, 255, 0), -1)
            
            cv2.imshow("Face Capture - Multi Mode", frame)
            
            if cv2.waitKey(int(Config.MULTI_CAPTURE_DELAY * 1000)) & 0xFF == ord('q'):
                print("❌ Capture cancelled")
                break
        
        self.cleanup()
        
        if captured_count == num_images:
            self.voice.speak("capture_complete")
            self.voice.speak("save_success", name=name)
            print(f"\n✨ Successfully captured {num_images} images for {name}")
            return True
        else:
            print(f"\n⚠️ Only captured {captured_count}/{num_images} images")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.camera:
            self.camera.release()
        cv2.destroyAllWindows()
        self.voice.shutdown()
        self.db.close()

def list_available_cameras():
    """List all available cameras"""
    available_cameras = []
    for i in range(5):  # Check first 5 indices
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                available_cameras.append(i)
            cap.release()
    return available_cameras

def main():
    """Main entry point for face capture"""
    print("\n" + "="*50)
    print("FACE CAPTURE MODULE")
    print("="*50)
    
    # Check available cameras
    available_cams = list_available_cameras()
    if available_cams:
        print(f"\n📷 Available cameras: {available_cams}")
        if len(available_cams) > 1:
            print(f"Using camera index: {available_cams[0]} (default)")
            print("If you want to use external camera, try index 1 or 2")
    else:
        print("❌ No cameras found!")
        return
    
    # Use first available camera (usually 0 is built-in, 1 is external)
    camera_id = available_cams[0]
    if len(available_cams) > 1 and 1 in available_cams:
        print("\n🎥 External camera detected! Using camera index 1")
        camera_id = 1
    
    capture = FaceCapture(camera_id=camera_id)
    
    while True:
        print("\nSelect capture mode:")
        print("1. Single face capture")
        print("2. Multiple face capture (10 photos)")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            name = input("Enter person's name: ").strip()
            if name:
                capture.capture_single_face(name)
            else:
                print("❌ Name cannot be empty")
        
        elif choice == '2':
            name = input("Enter person's name: ").strip()
            if name:
                capture.capture_multiple_faces(name)
            else:
                print("❌ Name cannot be empty")
        
        elif choice == '3':
            print("Exiting capture module...")
            break
        
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()