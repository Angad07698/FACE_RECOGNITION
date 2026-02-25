"""
Model Training and Management Module
Author: Angad Kadam
"""

import os
import pickle
import logging
from config import Config
from face_db import DatabaseManager
from voice_assistant import VoiceAssistant
from utils import save_encodings_to_file, load_encodings_from_file

logger = logging.getLogger(__name__)

class ModelTrainer:
    """Handles model training and management"""
    
    def __init__(self):
        self.voice = VoiceAssistant()
        self.db = DatabaseManager(self.voice)
    
    def sync_database_to_file(self):
        """Sync database encodings to backup file"""
        encodings, names = self.db.load_all_faces()
        
        if save_encodings_to_file(encodings, names):
            print(f"✅ Synced {len(names)} encodings to backup file")
            self.voice.speak("training_complete")
        else:
            print("❌ Failed to sync to backup file")
    
    def sync_file_to_database(self):
        """Sync backup file encodings to database"""
        encodings, names = load_encodings_from_file()
        
        if len(names) == 0:
            print("❌ No encodings found in backup file")
            return
        
        success_count = 0
        for name, encoding in zip(names, encodings):
            if self.db.add_face_encoding(name, encoding):
                success_count += 1
        
        print(f"✅ Synced {success_count}/{len(names)} encodings to database")
        self.voice.speak("training_complete")
    
    def show_statistics(self):
        """Show system statistics"""
        stats = self.db.get_user_stats()
        db_encodings, db_names = self.db.load_all_faces()
        file_encodings, file_names = load_encodings_from_file()
        
        print("\n" + "="*50)
        print("SYSTEM STATISTICS")
        print("="*50)
        print(f"Database users: {len(set(db_names))}")
        print(f"Database samples: {len(db_names)}")
        print(f"Backup file samples: {len(file_names)}")
        print("\nUser details:")
        print("-"*30)
        
        for stat in stats:
            print(f"\n📁 {stat['name']}")
            print(f"  ├─ Visits: {stat['visit_count']}")
            print(f"  ├─ Samples: {stat['total_samples']}")
            print(f"  └─ Last seen: {stat['last_seen']}")
    
    def cleanup(self):
        """Clean up resources"""
        self.db.close()

def main():
    """Main entry point"""
    print("\n" + "="*50)
    print("MODEL TRAINING & MANAGEMENT")
    print("="*50)
    
    trainer = ModelTrainer()
    
    while True:
        print("\nOptions:")
        print("1. Sync database to backup file")
        print("2. Sync backup file to database")
        print("3. Show statistics")
        print("4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            trainer.sync_database_to_file()
        elif choice == '2':
            trainer.sync_file_to_database()
        elif choice == '3':
            trainer.show_statistics()
        elif choice == '4':
            print("Exiting...")
            break
        else:
            print("❌ Invalid choice")
    
    trainer.cleanup()

if __name__ == "__main__":
    main()