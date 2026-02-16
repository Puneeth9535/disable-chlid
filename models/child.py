from bson.objectid import ObjectId
from datetime import datetime

class Child:
    def __init__(self, child_data):
        self.id = str(child_data['_id'])
        self.user_id = str(child_data['user_id'])
        self.name = child_data.get('name')
        self.age = child_data.get('age')
        self.avatar = child_data.get('avatar', 'child1')
        self.disabilities = child_data.get('disabilities', [])
        self.preferences = child_data.get('preferences', {})
        self.created_at = child_data.get('created_at')
        self.total_stars = child_data.get('total_stars', 0)
        self.badges = child_data.get('badges', [])
        self.current_streak = child_data.get('current_streak', 0)
        self.level = child_data.get('level', 1)
    
    @staticmethod
    def create(mongo, user_id, name, age, disabilities=None, preferences=None):
        """Create a new child profile"""
        child_data = {
            'user_id': ObjectId(user_id),
            'name': name,
            'age': age,
            'avatar': 'child1',
            'disabilities': disabilities or [],
            'preferences': preferences or {
                'voice_speed': 'normal',
                'visual_aids': True,
                'sound_effects': True,
                'difficulty_level': 1,
                'favorite_rewards': ['stars', 'badges'],
                'session_duration': 15,  # minutes
                'break_reminders': True
            },
            'created_at': datetime.utcnow(),
            'total_stars': 0,
            'badges': [],
            'current_streak': 0,
            'level': 1,
            'emotion_history': [],
            'engagement_scores': []
        }
        
        result = mongo.db.children.insert_one(child_data)
        child_data['_id'] = result.inserted_id
        return Child(child_data)
    
    @staticmethod
    def get_by_id(mongo, child_id):
        """Get child by ID"""
        child_data = mongo.db.children.find_one({'_id': ObjectId(child_id)})
        if child_data:
            return Child(child_data)
        return None
    
    @staticmethod
    def get_by_user(mongo, user_id):
        """Get all children for a user"""
        children = mongo.db.children.find({'user_id': ObjectId(user_id)})
        return [Child(c) for c in children]
    
    def add_stars(self, mongo, stars):
        """Add stars to child's total"""
        mongo.db.children.update_one(
            {'_id': ObjectId(self.id)},
            {'$inc': {'total_stars': stars}}
        )
        self.total_stars += stars
        self._check_level_up(mongo)
    
    def add_badge(self, mongo, badge):
        """Add a badge to child's collection"""
        if badge not in self.badges:
            mongo.db.children.update_one(
                {'_id': ObjectId(self.id)},
                {'$push': {'badges': badge}}
            )
            self.badges.append(badge)
    
    def _check_level_up(self, mongo):
        """Check if child should level up"""
        stars_per_level = 50
        new_level = (self.total_stars // stars_per_level) + 1
        if new_level > self.level:
            mongo.db.children.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': {'level': new_level}}
            )
            self.level = new_level
    
    def update_preferences(self, mongo, preferences):
        """Update child preferences"""
        mongo.db.children.update_one(
            {'_id': ObjectId(self.id)},
            {'$set': {'preferences': preferences}}
        )
        self.preferences = preferences
    
    def record_emotion(self, mongo, emotion, intensity=5):
        """Record emotion reading"""
        emotion_record = {
            'emotion': emotion,
            'intensity': intensity,
            'timestamp': datetime.utcnow()
        }
        mongo.db.children.update_one(
            {'_id': ObjectId(self.id)},
            {'$push': {'emotion_history': emotion_record}}
        )
    
    def record_engagement(self, mongo, score, lesson_id=None):
        """Record engagement score"""
        engagement_record = {
            'score': score,
            'lesson_id': lesson_id,
            'timestamp': datetime.utcnow()
        }
        mongo.db.children.update_one(
            {'_id': ObjectId(self.id)},
            {'$push': {'engagement_scores': engagement_record}}
        )
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'avatar': self.avatar,
            'disabilities': self.disabilities,
            'preferences': self.preferences,
            'total_stars': self.total_stars,
            'badges': self.badges,
            'level': self.level,
            'current_streak': self.current_streak
        }