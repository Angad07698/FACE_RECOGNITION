from voice_assistant import VoiceAssistant
import time
import logging

logging.basicConfig(level=logging.INFO)

print("Testing Voice Assistant...")
va = VoiceAssistant()

time.sleep(2)  # Give it time to initialize

# Test different phrases
va.speak("recognized_once", name="angad")
time.sleep(3)

va.speak("recognized_repeat", name="angad")
time.sleep(3)

va.speak("no_face_detected")
time.sleep(3)

# Test cooldown
print("Testing cooldown (should only speak once)...")
va.speak_with_cooldown("test", "no_face_detected")
va.speak_with_cooldown("test", "no_face_detected")  # This should be skipped
time.sleep(4)
va.speak_with_cooldown("test", "no_face_detected")  # This should work again

time.sleep(5)
va.shutdown()
print("Test complete")