from datetime import datetime, timedelta
import re

def format_time(seconds):
    """Format seconds into human-readable time"""
    if seconds < 60:
        return f"{int(seconds)} seconds"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"

def get_greeting():
    """Get time-appropriate greeting"""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning"
    elif 12 <= hour < 17:
        return "Good afternoon"
    elif 17 <= hour < 21:
        return "Good evening"
    else:
        return "Hello"

def sanitize_text(text):
    """Sanitize user input"""
    if not text:
        return ""
    # Remove potentially harmful characters
    text = re.sub(r'[<>\"\'&]', '', text)
    return text.strip()

def calculate_age(birth_date):
    """Calculate age from birth date"""
    today = datetime.today()
    age = today.year - birth_date.year
    if today.month < birth_date.month or \
       (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    return age

def get_difficulty_label(level):
    """Get human-readable difficulty label"""
    labels = {
        1: "Beginner",
        2: "Easy",
        3: "Medium",
        4: "Challenging",
        5: "Advanced"
    }
    return labels.get(level, "Unknown")

def get_category_color(category):
    """Get color for category"""
    colors = {
        'hygiene': '#4FC3F7',
        'self_care': '#81C784',
        'social_skills': '#FFB74D',
        'emotional_regulation': '#BA68C8'
    }
    return colors.get(category, '#90A4AE')

def format_date(date_obj):
    """Format date for display"""
    if not date_obj:
        return "Never"
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj)
    return date_obj.strftime("%B %d, %Y")

def get_streak_message(streak):
    """Get encouraging message based on streak"""
    if streak == 0:
        return "Start your streak today!"
    elif streak == 1:
        return "1 day streak! Keep going!"
    elif streak < 7:
        return f"{streak} day streak! You're on fire! 🔥"
    elif streak < 30:
        return f"{streak} days! Incredible dedication! ⭐"
    else:
        return f"{streak} days! You're a champion! 🏆"