import pyttsx3
import threading
import queue
import time
import logging
import json
import os
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class VoiceAssistant:
    def __init__(self):
        self.engine = None
        self.voice_queue = queue.Queue()
        self.speaking = False
        self.running = True
        self.last_spoken = {}
        self.cooldown_seconds = 3
        self.pronunciations = self.load_pronunciations()
        
        # Start worker thread
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()
        
        # Initialize TTS
        self._init_engine()
    
    def load_pronunciations(self):
        """Load custom pronunciations from JSON file"""
        try:
            if os.path.exists('voice_responses.json'):
                with open('voice_responses.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('pronunciations', {})
        except Exception as e:
            logger.error(f"Error loading pronunciations: {e}")
        return {}
    
    def _init_engine(self):
        """Initialize TTS engine"""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)    # Speed of speech
            self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
            
            # Get available voices
            voices = self.engine.getProperty('voices')
            
            # Try to set a female voice (usually index 1)
            if len(voices) > 1:
                self.engine.setProperty('voice', voices[1].id)
            
            logger.info("TTS Engine initialized successfully")
        except Exception as e:
            logger.error(f"TTS Engine initialization failed: {e}")
            self.engine = None
    
    def _apply_pronunciation(self, text):
        """Replace names with their phonetic pronunciations"""
        for name, pronunciation in self.pronunciations.items():
            text = text.replace(name, pronunciation)
        return text
    
    def speak(self, phrase_key, **kwargs):
        """Queue a voice message"""
        try:
            # Load responses
            if os.path.exists('voice_responses.json'):
                with open('voice_responses.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    responses = data.get('responses', {})
                    
                    if phrase_key in responses:
                        message = responses[phrase_key].format(**kwargs)
                        # Apply custom pronunciations
                        message = self._apply_pronunciation(message)
                        self.voice_queue.put(message)
                        logger.info(f"VOICE QUEUED: {message}")
        except Exception as e:
            logger.error(f"Error queuing voice: {e}")
    
    def speak_with_cooldown(self, key, phrase_key, **kwargs):
        """Speak with cooldown to prevent spam"""
        now = time.time()
        
        if key not in self.last_spoken or (now - self.last_spoken[key]) > self.cooldown_seconds:
            self.speak(phrase_key, **kwargs)
            self.last_spoken[key] = now
    
    def _worker(self):
        """Background thread to process voice queue"""
        while self.running:
            try:
                if not self.voice_queue.empty() and self.engine:
                    message = self.voice_queue.get(timeout=1)
                    self.speaking = True
                    self.engine.say(message)
                    self.engine.runAndWait()
                    self.speaking = False
                    time.sleep(0.1)
                else:
                    time.sleep(0.1)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Voice worker error: {e}")
                self.speaking = False
    
    def shutdown(self):
        """Clean shutdown"""
        self.running = False
        if self.thread.is_alive():
            self.thread.join(timeout=2)
        if self.engine:
            self.engine.stop()