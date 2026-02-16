from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import LoginManager, login_required, current_user
from flask_pymongo import PyMongo
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from bson.objectid import ObjectId
from datetime import datetime
import os

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# Initialize extensions
mongo = PyMongo(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

# Make mongo available to other modules
app.config['mongo'] = mongo

# Import utilities
from utils.helpers import get_category_color

# Register Jinja filters
app.jinja_env.filters['category_color'] = get_category_color

# Import and register blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.lessons import lessons_bp
from routes.api import api_bp
from routes.assistant import assistant_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
app.register_blueprint(lessons_bp, url_prefix='/lessons')
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(assistant_bp, url_prefix='/assistant')

# User loader for Flask-Login
from models.user import User

@login_manager.user_loader
def load_user(user_id):
    user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

# Context processor to make user available in all templates
@app.context_processor
def inject_user():
    return dict(current_user=current_user)

# Home page route
@app.route('/')
def index():
    return render_template('index.html')

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('errors/500.html'), 500

# Initialize database with default data
def init_db():
    # Create indexes
    mongo.db.users.create_index('email', unique=True)
    mongo.db.children.create_index('user_id')
    mongo.db.progress.create_index([('child_id', 1), ('lesson_id', 1)])
    
    # Insert default lessons if not exist
    if mongo.db.lessons.count_documents({}) == 0:
        default_lessons = get_default_lessons()
        mongo.db.lessons.insert_many(default_lessons)

def get_default_lessons():
    return [
        {
            "title": "Washing Hands",
            "category": "hygiene",
            "difficulty": 1,
            "description": "Learn the proper way to wash your hands to stay healthy!",
            "icon": "https://img.icons8.com/fluency/96/washing-hands.png",
            "steps": [
                {"order": 1, "instruction": "Turn on the water", "audio": "Turn on the water tap.", "image": "wash_step1.png"},
                {"order": 2, "instruction": "Wet your hands", "audio": "Put your hands under the water to wet them.", "image": "wash_step2.png"},
                {"order": 3, "instruction": "Apply soap", "audio": "Take some soap and put it on your hands.", "image": "wash_step3.png"},
                {"order": 4, "instruction": "Rub hands together", "audio": "Rub your hands together for 20 seconds.", "image": "wash_step4.png"},
                {"order": 5, "instruction": "Rinse hands", "audio": "Rinse all the soap off your hands.", "image": "wash_step5.png"},
                {"order": 6, "instruction": "Dry hands", "audio": "Dry your hands with a clean towel.", "image": "wash_step6.png"}
            ],
            "rewards": {"stars": 5, "badge": "Clean Hands Hero"},
            "estimated_time": 5,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Brushing Teeth",
            "category": "hygiene",
            "difficulty": 1,
            "description": "Keep your teeth healthy and shiny by learning to brush properly!",
            "icon": "https://img.icons8.com/fluency/96/toothbrush.png",
            "steps": [
                {"order": 1, "instruction": "Get your toothbrush", "audio": "Pick up your toothbrush.", "image": "brush_step1.png"},
                {"order": 2, "instruction": "Apply toothpaste", "audio": "Put a pea-sized amount of toothpaste on your brush.", "image": "brush_step2.png"},
                {"order": 3, "instruction": "Brush front teeth", "audio": "Brush the front of your teeth in small circles.", "image": "brush_step3.png"},
                {"order": 4, "instruction": "Brush back teeth", "audio": "Brush the back teeth on both sides.", "image": "brush_step4.png"},
                {"order": 5, "instruction": "Brush tongue", "audio": "Gently brush your tongue.", "image": "brush_step5.png"},
                {"order": 6, "instruction": "Rinse mouth", "audio": "Rinse your mouth with water and spit.", "image": "brush_step6.png"}
            ],
            "rewards": {"stars": 5, "badge": "Sparkling Smile"},
            "estimated_time": 3,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Getting Dressed",
            "category": "self_care",
            "difficulty": 2,
            "description": "Learn to dress yourself step by step!",
            "icon": "https://img.icons8.com/fluency/96/clothes.png",
            "steps": [
                {"order": 1, "instruction": "Choose your clothes", "audio": "Pick the clothes you want to wear today.", "image": "dress_step1.png"},
                {"order": 2, "instruction": "Put on underwear", "audio": "Put on your underwear first.", "image": "dress_step2.png"},
                {"order": 3, "instruction": "Put on shirt", "audio": "Put your arms through the sleeves and pull the shirt over your head.", "image": "dress_step3.png"},
                {"order": 4, "instruction": "Put on pants", "audio": "Step into your pants one leg at a time.", "image": "dress_step4.png"},
                {"order": 5, "instruction": "Put on socks", "audio": "Put on your socks, one on each foot.", "image": "dress_step5.png"},
                {"order": 6, "instruction": "Put on shoes", "audio": "Put on your shoes and tie or fasten them.", "image": "dress_step6.png"}
            ],
            "rewards": {"stars": 6, "badge": "Dress Up Star"},
            "estimated_time": 10,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Saying Hello",
            "category": "social_skills",
            "difficulty": 1,
            "description": "Learn different ways to greet people!",
            "icon": "https://img.icons8.com/fluency/96/waving-hand.png",
            "steps": [
                {"order": 1, "instruction": "Look at the person", "audio": "Look at the person you want to greet.", "image": "hello_step1.png"},
                {"order": 2, "instruction": "Smile", "audio": "Give them a friendly smile.", "image": "hello_step2.png"},
                {"order": 3, "instruction": "Wave your hand", "audio": "Wave your hand to say hi.", "image": "hello_step3.png"},
                {"order": 4, "instruction": "Say hello", "audio": "Say hello or hi to them.", "image": "hello_step4.png"},
                {"order": 5, "instruction": "Ask how they are", "audio": "You can ask how are you doing.", "image": "hello_step5.png"}
            ],
            "rewards": {"stars": 4, "badge": "Friendly Greeter"},
            "estimated_time": 3,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Calming Down",
            "category": "emotional_regulation",
            "difficulty": 1,
            "description": "Learn techniques to calm down when feeling upset or anxious.",
            "icon": "https://img.icons8.com/fluency/96/spa-flower.png",
            "steps": [
                {"order": 1, "instruction": "Stop and notice", "audio": "Stop what you're doing and notice how you feel.", "image": "calm_step1.png"},
                {"order": 2, "instruction": "Take a deep breath in", "audio": "Breathe in slowly through your nose for 4 counts.", "image": "calm_step2.png"},
                {"order": 3, "instruction": "Hold your breath", "audio": "Hold your breath for 4 counts.", "image": "calm_step3.png"},
                {"order": 4, "instruction": "Breathe out slowly", "audio": "Breathe out slowly through your mouth for 4 counts.", "image": "calm_step4.png"},
                {"order": 5, "instruction": "Repeat 3 times", "audio": "Do this breathing 3 more times.", "image": "calm_step5.png"},
                {"order": 6, "instruction": "Think of something happy", "audio": "Think of something that makes you happy.", "image": "calm_step6.png"}
            ],
            "rewards": {"stars": 5, "badge": "Calm Champion"},
            "estimated_time": 5,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Taking Turns",
            "category": "social_skills",
            "difficulty": 2,
            "description": "Learn how to take turns when playing with others!",
            "icon": "https://img.icons8.com/fluency/96/synchronize.png",
            "steps": [
                {"order": 1, "instruction": "Wait for your turn", "audio": "Wait patiently while someone else has their turn.", "image": "turn_step1.png"},
                {"order": 2, "instruction": "Watch and listen", "audio": "Watch what the other person is doing.", "image": "turn_step2.png"},
                {"order": 3, "instruction": "Say 'your turn'", "audio": "When you're done, say your turn to let the next person go.", "image": "turn_step3.png"},
                {"order": 4, "instruction": "Be patient", "audio": "Be patient and don't interrupt.", "image": "turn_step4.png"},
                {"order": 5, "instruction": "Celebrate together", "audio": "Have fun and celebrate with your friends!", "image": "turn_step5.png"}
            ],
            "rewards": {"stars": 5, "badge": "Turn-Taking Pro"},
            "estimated_time": 5,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Recognizing Feelings",
            "category": "emotional_regulation",
            "difficulty": 2,
            "description": "Learn to identify and name different emotions!",
            "icon": "https://img.icons8.com/fluency/96/smiling.png",
            "steps": [
                {"order": 1, "instruction": "Look at faces", "audio": "Look at different facial expressions.", "image": "feeling_step1.png"},
                {"order": 2, "instruction": "Happy face", "audio": "A smile means someone is happy!", "image": "feeling_step2.png"},
                {"order": 3, "instruction": "Sad face", "audio": "A frown or tears mean someone is sad.", "image": "feeling_step3.png"},
                {"order": 4, "instruction": "Angry face", "audio": "Tight lips and furrowed brows show anger.", "image": "feeling_step4.png"},
                {"order": 5, "instruction": "Scared face", "audio": "Wide eyes and open mouth can show fear.", "image": "feeling_step5.png"},
                {"order": 6, "instruction": "Check your feelings", "audio": "How are you feeling right now?", "image": "feeling_step6.png"}
            ],
            "rewards": {"stars": 6, "badge": "Feelings Detective"},
            "estimated_time": 7,
            "created_at": datetime.utcnow()
        },
        {
            "title": "Organizing My Backpack",
            "category": "self_care",
            "difficulty": 2,
            "description": "Learn to keep your backpack neat and organized!",
            "icon": "https://img.icons8.com/fluency/96/backpack.png",
            "steps": [
                {"order": 1, "instruction": "Empty your backpack", "audio": "Take everything out of your backpack.", "image": "backpack_step1.png"},
                {"order": 2, "instruction": "Sort items", "audio": "Make piles for different things: books, papers, supplies.", "image": "backpack_step2.png"},
                {"order": 3, "instruction": "Throw away trash", "audio": "Throw away any trash or old papers.", "image": "backpack_step3.png"},
                {"order": 4, "instruction": "Pack books first", "audio": "Put your books in the big pocket.", "image": "backpack_step4.png"},
                {"order": 5, "instruction": "Add supplies", "audio": "Put pencils and supplies in the small pockets.", "image": "backpack_step5.png"},
                {"order": 6, "instruction": "Zip it up", "audio": "Close all the zippers on your backpack.", "image": "backpack_step6.png"}
            ],
            "rewards": {"stars": 6, "badge": "Organization Master"},
            "estimated_time": 10,
            "created_at": datetime.utcnow()
        }
    ]

# Run initialization
with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)