import pyttsx3
import speech_recognition as sr
from threading import Thread
import queue

class SpeechEngine:
    def __init__(self, voice_speed='normal'):
        self.engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        
        # Set voice properties
        self._set_voice_speed(voice_speed)
        
        # Start speech thread
        self.speech_thread = Thread(target=self._speech_worker, daemon=True)
        self.speech_thread.start()
    
    def _set_voice_speed(self, speed):
        speeds = {
            'slow': 120,
            'normal': 150,
            'fast': 180
        }
        rate = speeds.get(speed, 150)
        self.engine.setProperty('rate', rate)
        
        # Set child-friendly voice
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
    
    def _speech_worker(self):
        while True:
            text = self.speech_queue.get()
            if text is None:
                break
            self.is_speaking = True
            self.engine.say(text)
            self.engine.runAndWait()
            self.is_speaking = False
    
    def speak(self, text):
        """Add text to speech queue"""
        self.speech_queue.put(text)
    
    def stop_speaking(self):
        """Stop current speech"""
        self.engine.stop()
        # Clear queue
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def listen(self, timeout=5):
        """Listen for speech input"""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            return None
    
    def cleanup(self):
        """Clean up resources"""
        self.speech_queue.put(None)
        self.engine.stop()


class WebSpeechEngine:
    """Browser-based speech engine using Web Speech API"""
    
    @staticmethod
    def get_speak_config(text, voice_speed='normal'):
        speeds = {
            'slow': 0.7,
            'normal': 1.0,
            'fast': 1.3
        }
        return {
            'text': text,
            'rate': speeds.get(voice_speed, 1.0),
            'pitch': 1.1,  # Slightly higher pitch for friendliness
            'volume': 1.0
        }
    
    @staticmethod
    def get_recognition_config():
        return {
            'continuous': False,
            'interimResults': True,
            'lang': 'en-US'
        }