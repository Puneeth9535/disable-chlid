import re
from datetime import datetime

class ConversationEngine:
    def __init__(self, child):
        self.child = child
        self.context = {
            'last_topic': None,
            'emotion_state': 'neutral',
            'conversation_history': []
        }
        
        # Intent patterns
        self.intents = {
            'greeting': [
                r'\b(hi|hello|hey|good morning|good afternoon|good evening)\b',
            ],
            'help': [
                r'\b(help|assist|support|what can you do)\b',
            ],
            'lesson_request': [
                r'\b(learn|teach|practice|lesson|skill)\b',
                r'\b(wash|brush|dress|clean)\b',
            ],
            'game_request': [
                r'\b(play|game|fun|activity)\b',
            ],
            'emotional_support': [
                r'\b(sad|angry|scared|upset|frustrated|anxious|worried)\b',
                r'\b(feel|feeling|emotion)\b',
            ],
            'positive_emotion': [
                r'\b(happy|excited|great|awesome|wonderful|good)\b',
            ],
            'farewell': [
                r'\b(bye|goodbye|see you|later|goodnight)\b',
            ],
            'progress_check': [
                r'\b(stars|badges|progress|level|how am i doing)\b',
            ],
            'story_request': [
                r'\b(story|read|tell me)\b',
            ],
            'routine_help': [
                r'\b(routine|schedule|what should i do|next)\b',
            ]
        }
        
        # Responses based on intent and emotion
        self.responses = {
            'greeting': {
                'neutral': [
                    f"Hi {child.name}! 🌟 I'm so happy to see you! What would you like to do today?",
                    f"Hello, {child.name}! 👋 Ready for some fun learning?",
                ],
                'sad': [
                    f"Hi {child.name}. I'm here for you. 💙 Would you like to talk or maybe do something fun together?",
                ],
                'happy': [
                    f"Hey {child.name}! 🎉 You seem happy today! That's wonderful! What shall we do?",
                ]
            },
            'help': {
                'default': [
                    f"I'm your learning buddy, {child.name}! I can help you with:\n"
                    "🧼 Learning life skills like washing hands\n"
                    "🎮 Playing fun educational games\n"
                    "📖 Reading stories together\n"
                    "💭 Talking about feelings\n"
                    "What sounds good to you?",
                ]
            },
            'lesson_request': {
                'default': [
                    "Great choice! 🌟 Learning new skills is awesome! Would you like to practice:\n"
                    "🧼 Hygiene (washing hands, brushing teeth)\n"
                    "👕 Self-care (getting dressed, organizing)\n"
                    "🤝 Social skills (saying hello, taking turns)\n"
                    "💭 Managing feelings (calming down, recognizing emotions)",
                ]
            },
            'game_request': {
                'default': [
                    "Yay, game time! 🎮 We have some fun games:\n"
                    "😊 Emotion Match - Match feelings to faces\n"
                    "📋 Routine Builder - Put steps in order\n"
                    "📚 Social Stories - Interactive adventures\n"
                    "🌬️ Calm Breathing - Relaxation fun\n"
                    "Which one sounds fun?",
                ]
            },
            'emotional_support': {
                'sad': [
                    f"I'm sorry you're feeling sad, {child.name}. 💙 It's okay to feel this way. "
                    "Would you like to:\n"
                    "🌬️ Try some calming breaths together?\n"
                    "📖 Hear a happy story?\n"
                    "💭 Talk about what's making you sad?",
                ],
                'angry': [
                    f"{child.name}, I can see you're feeling angry. 💜 That's a big feeling! "
                    "Let's try something:\n"
                    "🌬️ Take 3 deep breaths with me\n"
                    "🦁 Squeeze and release like a lion\n"
                    "💭 Tell me what happened",
                ],
                'scared': [
                    f"It's okay to feel scared sometimes, {child.name}. 💚 I'm right here with you. "
                    "Would you like to:\n"
                    "🌬️ Do some calming breaths?\n"
                    "💭 Tell me what's worrying you?\n"
                    "📖 Hear a brave story?",
                ],
                'anxious': [
                    f"I understand, {child.name}. 💛 Feeling worried is hard. Let's try:\n"
                    "🌬️ Slow breathing together\n"
                    "🧮 Count 5 things you can see\n"
                    "💭 Talk about what's on your mind",
                ]
            },
            'positive_emotion': {
                'default': [
                    f"That's wonderful, {child.name}! 🎉 I love seeing you happy! "
                    "Would you like to:\n"
                    "⭐ Learn something new?\n"
                    "🎮 Play a fun game?\n"
                    "📖 Read an exciting story?",
                ]
            },
            'farewell': {
                'default': [
                    f"Goodbye, {child.name}! 👋 You did amazing today! See you next time! 🌟",
                    f"Bye bye, {child.name}! 💙 Remember, you're awesome! Come back soon!",
                ]
            },
            'progress_check': {
                'default': [
                    f"Let me check, {child.name}! 📊\n"
                    f"⭐ Stars: {child.total_stars}\n"
                    f"🏆 Level: {child.level}\n"
                    f"🎖️ Badges: {len(child.badges)}\n"
                    "You're doing amazing! Keep it up! 🌟",
                ]
            },
            'default': {
                'default': [
                    f"I heard you, {child.name}! Would you like to:\n"
                    "📚 Learn a new skill?\n"
                    "🎮 Play a game?\n"
                    "💭 Talk about how you're feeling?",
                ]
            }
        }
    
    def detect_intent(self, message):
        """Detect the intent from user message"""
        message_lower = message.lower()
        
        for intent, patterns in self.intents.items():
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    return intent
        
        return 'default'
    
    def process_message(self, message, emotion=None):
        """Process user message and generate response"""
        intent = self.detect_intent(message)
        
        # Update emotion context if detected
        if emotion:
            self.context['emotion_state'] = emotion.get('emotion', 'neutral')
        
        # Get appropriate response
        emotion_state = self.context['emotion_state']
        intent_responses = self.responses.get(intent, self.responses['default'])
        
        if emotion_state in intent_responses:
            responses = intent_responses[emotion_state]
        elif 'default' in intent_responses:
            responses = intent_responses['default']
        else:
            responses = self.responses['default']['default']
        
        # Select response
        import random
        response = random.choice(responses)
        
        # Update context
        self.context['last_topic'] = intent
        self.context['conversation_history'].append({
            'user': message,
            'assistant': response,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return {
            'text': response,
            'intent': intent,
            'emotion_state': emotion_state,
            'suggestions': self._get_suggestions(intent)
        }
    
    def _get_suggestions(self, intent):
        """Get quick reply suggestions based on intent"""
        suggestions_map = {
            'greeting': ['Learn something new', 'Play a game', 'How am I doing?'],
            'help': ['Hygiene skills', 'Social skills', 'Play games'],
            'lesson_request': ['Washing hands', 'Brushing teeth', 'Getting dressed'],
            'game_request': ['Emotion Match', 'Routine Builder', 'Calm Breathing'],
            'emotional_support': ['Try calming breaths', 'Tell me more', 'Play a game'],
            'positive_emotion': ['Learn something', 'Play a game', 'Check progress'],
            'default': ['Help me', 'Play a game', 'Learn skills']
        }
        
        return suggestions_map.get(intent, suggestions_map['default'])