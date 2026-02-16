from bson.objectid import ObjectId
from datetime import datetime

class Lesson:
    def __init__(self, lesson_data):
        self.id = str(lesson_data['_id'])
        self.title = lesson_data.get('title')
        self.category = lesson_data.get('category')
        self.difficulty = lesson_data.get('difficulty', 1)
        self.description = lesson_data.get('description')
        self.icon = lesson_data.get('icon')
        self.steps = lesson_data.get('steps', [])
        self.rewards = lesson_data.get('rewards', {})
        self.estimated_time = lesson_data.get('estimated_time', 5)
        self.created_at = lesson_data.get('created_at')
    
    @staticmethod
    def get_all(mongo):
        """Get all lessons"""
        lessons = mongo.db.lessons.find()
        return [Lesson(l) for l in lessons]
    
    @staticmethod
    def get_by_id(mongo, lesson_id):
        """Get lesson by ID"""
        lesson_data = mongo.db.lessons.find_one({'_id': ObjectId(lesson_id)})
        if lesson_data:
            return Lesson(lesson_data)
        return None
    
    @staticmethod
    def get_by_category(mongo, category):
        """Get lessons by category"""
        lessons = mongo.db.lessons.find({'category': category})
        return [Lesson(l) for l in lessons]
    
    @staticmethod
    def get_categories(mongo):
        """Get all unique categories"""
        categories = mongo.db.lessons.distinct('category')
        category_info = {
            'hygiene': {
                'name': 'Hygiene',
                'icon': 'https://img.icons8.com/fluency/96/hand-soap.png',
                'color': '#4FC3F7'
            },
            'self_care': {
                'name': 'Self Care',
                'icon': 'https://img.icons8.com/fluency/96/heart-health.png',
                'color': '#81C784'
            },
            'social_skills': {
                'name': 'Social Skills',
                'icon': 'https://img.icons8.com/fluency/96/conference-call.png',
                'color': '#FFB74D'
            },
            'emotional_regulation': {
                'name': 'Emotional Regulation',
                'icon': 'https://img.icons8.com/fluency/96/meditation.png',
                'color': '#BA68C8'
            }
        }
        return [(cat, category_info.get(cat, {'name': cat.title(), 'icon': '', 'color': '#90A4AE'})) 
                for cat in categories]
    
    def get_total_steps(self):
        """Get total number of steps"""
        return len(self.steps)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'category': self.category,
            'difficulty': self.difficulty,
            'description': self.description,
            'icon': self.icon,
            'steps': self.steps,
            'rewards': self.rewards,
            'estimated_time': self.estimated_time,
            'total_steps': self.get_total_steps()
        }