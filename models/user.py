from flask_login import UserMixin
from bson.objectid import ObjectId
from datetime import datetime
import bcrypt

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.email = user_data.get('email')
        self.name = user_data.get('name')
        self.role = user_data.get('role', 'parent')  # parent, therapist, admin
        self.avatar = user_data.get('avatar', 'default')
        self.created_at = user_data.get('created_at')
        self.settings = user_data.get('settings', {})
    
    @staticmethod
    def create_user(mongo, name, email, password, role='parent'):
        """Create a new user"""
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_data = {
            'name': name,
            'email': email.lower(),
            'password': hashed_password,
            'role': role,
            'avatar': 'default',
            'created_at': datetime.utcnow(),
            'settings': {
                'notifications': True,
                'sound_effects': True,
                'voice_speed': 'normal',
                'theme': 'light'
            }
        }
        
        result = mongo.db.users.insert_one(user_data)
        user_data['_id'] = result.inserted_id
        return User(user_data)
    
    @staticmethod
    def get_by_email(mongo, email):
        """Get user by email"""
        user_data = mongo.db.users.find_one({'email': email.lower()})
        if user_data:
            return User(user_data), user_data.get('password')
        return None, None
    
    @staticmethod
    def get_by_id(mongo, user_id):
        """Get user by ID"""
        user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data)
        return None
    
    @staticmethod
    def verify_password(stored_password, provided_password):
        """Verify password"""
        return bcrypt.checkpw(provided_password.encode('utf-8'), stored_password)
    
    def update_settings(self, mongo, settings):
        """Update user settings"""
        mongo.db.users.update_one(
            {'_id': ObjectId(self.id)},
            {'\$set': {'settings': settings}}
        )
        self.settings = settings
    
    def get_children(self, mongo):
        """Get all children associated with this user"""
        children = mongo.db.children.find({'user_id': ObjectId(self.id)})
        return list(children)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'avatar': self.avatar,
            'settings': self.settings
        }