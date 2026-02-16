/**
 * LifeSkills Buddy - Speech Engine
 * Text-to-speech and speech recognition functionality
 */

class SpeechEngine {
    constructor(options = {}) {
        this.rate = options.rate || 0.9;
        this.pitch = options.pitch || 1.1;
        this.volume = options.volume || 1.0;
        this.voice = null;
        this.isSupported = 'speechSynthesis' in window;
        this.recognition = null;
        this.isListening = false;
        
        this.init();
    }
    
    init() {
        if (this.isSupported) {
            // Load voices
            if (speechSynthesis.onvoiceschanged !== undefined) {
                speechSynthesis.onvoiceschanged = () => this.loadVoices();
            }
            this.loadVoices();
        }
        
        // Initialize speech recognition
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';
        }
    }
    
    loadVoices() {
        const voices = speechSynthesis.getVoices();
        
        // Try to find a child-friendly voice
        this.voice = voices.find(voice => 
            voice.name.includes('Female') || 
            voice.name.includes('Samantha') ||
            voice.name.includes('Victoria') ||
            voice.name.includes('Google UK English Female')
        ) || voices[0];
    }
    
    speak(text, options = {}) {
        return new Promise((resolve, reject) => {
            if (!this.isSupported) {
                reject(new Error('Speech synthesis not supported'));
                return;
            }
            
            // Cancel any ongoing speech
            speechSynthesis.cancel();
            
            // Remove emojis for cleaner speech
            const cleanText = text
                .replace(/[\u{1F600}-\u{1F64F}]/gu, '')
                .replace(/[\u{1F300}-\u{1F5FF}]/gu, '')
                .replace(/[\u{1F680}-\u{1F6FF}]/gu, '')
                .replace(/[\u{2600}-\u{26FF}]/gu, '')
                .replace(/[\u{2700}-\u{27BF}]/gu, '')
                .replace(/[\u{1F900}-\u{1F9FF}]/gu, '');
            
            const utterance = new SpeechSynthesisUtterance(cleanText);
            utterance.rate = options.rate || this.rate;
            utterance.pitch = options.pitch || this.pitch;
            utterance.volume = options.volume || this.volume;
            
            if (this.voice) {
                utterance.voice = this.voice;
            }
            
            utterance.onend = () => resolve();
            utterance.onerror = (event) => reject(event.error);
            
            speechSynthesis.speak(utterance);
        });
    }
    
    stop() {
        if (this.isSupported) {
            speechSynthesis.cancel();
        }
    }
    
    pause() {
        if (this.isSupported) {
            speechSynthesis.pause();
        }
    }
    
    resume() {
        if (this.isSupported) {
            speechSynthesis.resume();
        }
    }
    
    listen(options = {}) {
        return new Promise((resolve, reject) => {
            if (!this.recognition) {
                reject(new Error('Speech recognition not supported'));
                return;
            }
            
            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                resolve(transcript);
            };
            
            this.recognition.onerror = (event) => {
                reject(event.error);
            };
            
            this.recognition.onend = () => {
                this.isListening = false;
            };
            
            this.isListening = true;
            this.recognition.start();
        });
    }
    
    stopListening() {
        if (this.recognition && this.isListening) {
            this.recognition.stop();
            this.isListening = false;
        }
    }
    
    setRate(rate) {
        this.rate = Math.max(0.5, Math.min(2, rate));
    }
    
    setPitch(pitch) {
        this.pitch = Math.max(0.5, Math.min(2, pitch));
    }
    
    setVolume(volume) {
        this.volume = Math.max(0, Math.min(1, volume));
    }
}

// Create global instance
window.SpeechEngine = new SpeechEngine();

// Convenience functions
window.speak = (text, options) => window.SpeechEngine.speak(text, options);
window.stopSpeaking = () => window.SpeechEngine.stop();
window.listen = (options) => window.SpeechEngine.listen(options);
window.stopListening = () => window.SpeechEngine.stopListening();