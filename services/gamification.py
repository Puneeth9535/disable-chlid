from datetime import datetime, timedelta

class GamificationEngine:
    def __init__(self, mongo, child):
        self.mongo = mongo
        self.child = child
        
        # Badge definitions
        self.badge_definitions = {
            'first_lesson': {
                'name': 'First Steps',
                'description': 'Completed your first lesson!',
                'icon': '🌟',
                'requirement': lambda stats: stats['completed_lessons'] >= 1
            },
            'streak_3': {
                'name': 'On Fire',
                'description': '3 day learning streak!',
                'icon': '🔥',
                'requirement': lambda stats: stats['streak'] >= 3
            },
            'streak_7': {
                'name': 'Week Warrior',
                'description': '7 day learning streak!',
                'icon': '⚔️',
                'requirement': lambda stats: stats['streak'] >= 7
            },
            'star_collector_50': {
                'name': 'Star Collector',
                'description': 'Collected 50 stars!',
                'icon': '✨',
                'requirement': lambda stats: stats['total_stars'] >= 50
            },
            'star_collector_100': {
                'name': 'Star Master',
                'description': 'Collected 100 stars!',
                'icon': '🌠',
                'requirement': lambda stats: stats['total_stars'] >= 100
            },
            'hygiene_hero': {
                'name': 'Hygiene Hero',
                'description': 'Completed all hygiene lessons!',
                'icon': '🧼',
                'requirement': lambda stats: stats.get('hygiene_complete', False)
            },
            'social_butterfly': {
                'name': 'Social Butterfly',
                'description': 'Completed all social skills lessons!',
                'icon': '🦋',
                'requirement': lambda stats: stats.get('social_complete', False)
            },
            'calm_master': {
                'name': 'Calm Master',
                'description': 'Completed emotional regulation lessons!',
                'icon': '🧘',
                'requirement': lambda stats: stats.get('emotion_complete', False)
            }
        }
        
        # Level thresholds
        self.level_thresholds = [
            0, 50, 120, 200, 300, 420, 560, 720, 900, 1100
        ]
        
        # Reward sounds
        self.sounds = {
            'star': 'star_collect.mp3',
            'badge': 'badge_unlock.mp3',
            'level_up': 'level_up.mp3',
            'complete': 'lesson_complete.mp3',
            'encouragement': 'encouragement.mp3'
        }
    
    def award_stars(self, stars, reason='lesson completion'):
        """Award stars to the child"""
        self.child.add_stars(self.mongo, stars)
        
        # Check for level up
        old_level = self._calculate_level(self.child.total_stars - stars)
        new_level = self._calculate_level(self.child.total_stars)
        
        level_up = new_level > old_level
        
        return {
            'stars_awarded': stars,
            'total_stars': self.child.total_stars,
            'level_up': level_up,
            'new_level': new_level if level_up else None,
            'sound': self.sounds['level_up'] if level_up else self.sounds['star']
        }
    
    def _calculate_level(self, stars):
        """Calculate level from stars"""
        for i, threshold in enumerate(self.level_thresholds):
            if stars < threshold:
                return max(1, i)
        return len(self.level_thresholds)
    
    def check_badges(self, stats):
        """Check and award any earned badges"""
        new_badges = []
        
        for badge_id, badge_def in self.badge_definitions.items():
            if badge_id not in self.child.badges:
                if badge_def['requirement'](stats):
                    self.child.add_badge(self.mongo, badge_id)
                    new_badges.append({
                        'id': badge_id,
                        'name': badge_def['name'],
                        'description': badge_def['description'],
                        'icon': badge_def['icon']
                    })
        
        return new_badges
    
    def get_encouragement(self, context='general'):
        """Get encouraging message based on context"""
        encouragements = {
            'general': [
                "You're doing amazing! 🌟",
                "Keep up the great work! ⭐",
                "I'm so proud of you! 💪",
                "You're a superstar! 🌠"
            ],
            'struggle': [
                "It's okay, let's try again! 💪",
                "You've got this! I believe in you! 🌈",
                "Every expert was once a beginner! ⭐",
                "Mistakes help us learn! 🌟"
            ],
            'completion': [
                "Fantastic job! You did it! 🎉",
                "Woohoo! Amazing work! 🏆",
                "You're incredible! 🌟",
                "That was awesome! ⭐"
            ],
            'progress': [
                "Look how far you've come! 📈",
                "You're getting better every day! 🌱",
                "Practice makes progress! 💪",
                "You're on your way to being a pro! 🎯"
            ]
        }
        
        import random
        messages = encouragements.get(context, encouragements['general'])
        return random.choice(messages)
    
    def calculate_engagement_score(self, session_data):
        """Calculate engagement score from session data"""
        score = 0
        max_score = 100
        
        # Time on task (up to 30 points)
        expected_time = session_data.get('expected_time', 300)  # 5 min default
        actual_time = session_data.get('actual_time', 0)
        time_ratio = min(1.5, actual_time / expected_time) if expected_time > 0 else 0
        score += min(30, time_ratio * 20)
        
        # Completion rate (up to 30 points)
        completion = session_data.get('completion_percentage', 0)
        score += (completion / 100) * 30
        
        # Interaction frequency (up to 20 points)
        interactions = session_data.get('interactions', 0)
        expected_interactions = session_data.get('expected_interactions', 10)
        if expected_interactions > 0:
            interaction_ratio = min(2, interactions / expected_interactions)
            score += min(20, interaction_ratio * 10)
        
        # Correct responses (up to 20 points)
        correct = session_data.get('correct_responses', 0)
        total = session_data.get('total_responses', 1)
        accuracy = correct / total if total > 0 else 0
        score += accuracy * 20
        
        return min(max_score, int(score))
    
    def get_progress_celebration(self):
        """Get appropriate celebration based on progress"""
        total_stars = self.child.total_stars
        level = self.child.level
        badges = len(self.child.badges)
        
        celebrations = []
        
        # Check milestones
        if total_stars >= 100 and 'star_collector_100' in self.child.badges:
            celebrations.append({
                'type': 'milestone',
                'message': "🌠 100 Stars! You're a Star Master!",
                'animation': 'confetti'
            })
        elif total_stars >= 50:
            celebrations.append({
                'type': 'milestone',
                'message': "✨ 50 Stars! You're a Star Collector!",
                'animation': 'stars'
            })
        
        if level >= 5:
            celebrations.append({
                'type': 'level',
                'message': f"🎉 Level {level}! You're becoming an expert!",
                'animation': 'level_up'
            })
        
        return celebrations