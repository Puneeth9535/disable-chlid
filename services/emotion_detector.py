from textblob import TextBlob
import re

class EmotionDetector:
    def __init__(self):
        # Emotion keywords with intensity weights
        self.emotion_keywords = {
            'happy': {
                'keywords': ['happy', 'glad', 'joy', 'excited', 'great', 'awesome', 
                           'wonderful', 'fantastic', 'yay', 'fun', 'love', 'like'],
                'emojis': ['😊', '😃', '😄', '🎉', '❤️', '💕', '😍']
            },
            'sad': {
                'keywords': ['sad', 'unhappy', 'cry', 'crying', 'tears', 'upset', 
                           'miss', 'lonely', 'blue', 'down', 'hurt'],
                'emojis': ['😢', '😭', '😞', '😔', '💔']
            },
            'angry': {
                'keywords': ['angry', 'mad', 'furious', 'annoyed', 'frustrated', 
                           'hate', 'mean', 'unfair', 'stupid'],
                'emojis': ['😠', '😡', '🤬', '💢']
            },
            'scared': {
                'keywords': ['scared', 'afraid', 'fear', 'nervous', 'worried', 
                           'anxious', 'frighten', 'scary', 'nightmare'],
                'emojis': ['😨', '😰', '😱', '😥']
            },
            'confused': {
                'keywords': ['confused', 'confuse', 'understand', "don't know", 
                           'hard', 'difficult', 'help', 'lost'],
                'emojis': ['😕', '🤔', '❓']
            },
            'tired': {
                'keywords': ['tired', 'sleepy', 'exhausted', 'yawn', 'rest', 
                           'nap', 'sleep', 'boring', 'bored'],
                'emojis': ['😴', '🥱', '😪']
            }
        }
        
        # Intensity modifiers
        self.intensity_modifiers = {
            'very': 2,
            'really': 2,
            'so': 1.5,
            'extremely': 2.5,
            'a bit': 0.5,
            'little': 0.5,
            'kind of': 0.7,
            'super': 2
        }
    
    def detect_emotion(self, text):
        """Detect emotion from text"""
        if not text:
            return None
        
        text_lower = text.lower()
        
        # Check for emotion keywords
        detected_emotions = {}
        
        for emotion, data in self.emotion_keywords.items():
            score = 0
            
            # Check keywords
            for keyword in data['keywords']:
                if keyword in text_lower:
                    score += 1
                    
                    # Check for intensity modifiers
                    for modifier, multiplier in self.intensity_modifiers.items():
                        if f"{modifier} {keyword}" in text_lower:
                            score *= multiplier
                            break
            
            # Check emojis
            for emoji in data['emojis']:
                if emoji in text:
                    score += 1.5
            
            if score > 0:
                detected_emotions[emotion] = score
        
        # Get sentiment analysis backup
        blob = TextBlob(text)
        sentiment = blob.sentiment.polarity
        
        # If no keywords found, use sentiment
        if not detected_emotions:
            if sentiment > 0.3:
                detected_emotions['happy'] = sentiment * 5
            elif sentiment < -0.3:
                # Determine negative emotion type
                detected_emotions['sad'] = abs(sentiment) * 5
        
        # Return highest scoring emotion
        if detected_emotions:
            primary_emotion = max(detected_emotions, key=detected_emotions.get)
            intensity = min(10, max(1, int(detected_emotions[primary_emotion] * 2)))
            
            return {
                'emotion': primary_emotion,
                'intensity': intensity,
                'all_emotions': detected_emotions,
                'sentiment': sentiment
            }
        
        return {
            'emotion': 'neutral',
            'intensity': 5,
            'all_emotions': {},
            'sentiment': sentiment
        }
    
    def get_emotion_response_tone(self, emotion):
        """Get appropriate response tone for emotion"""
        tones = {
            'happy': {
                'tone': 'enthusiastic',
                'emoji_set': ['🎉', '⭐', '🌟', '💫', '😊'],
                'energy': 'high'
            },
            'sad': {
                'tone': 'gentle',
                'emoji_set': ['💙', '🤗', '💜', '🌈'],
                'energy': 'low'
            },
            'angry': {
                'tone': 'calm',
                'emoji_set': ['💚', '🌿', '☮️'],
                'energy': 'moderate'
            },
            'scared': {
                'tone': 'reassuring',
                'emoji_set': ['💛', '🛡️', '🤗', '✨'],
                'energy': 'low'
            },
            'confused': {
                'tone': 'patient',
                'emoji_set': ['💡', '🌟', '👍'],
                'energy': 'moderate'
            },
            'tired': {
                'tone': 'soothing',
                'emoji_set': ['🌙', '💤', '☁️'],
                'energy': 'low'
            },
            'neutral': {
                'tone': 'friendly',
                'emoji_set': ['😊', '🌟', '✨'],
                'energy': 'moderate'
            }
        }
        
        return tones.get(emotion, tones['neutral'])