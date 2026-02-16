from datetime import datetime, timedelta
from models.lesson import Lesson
from models.progress import Progress

class AdaptiveEngine:
    def __init__(self, mongo, child):
        self.mongo = mongo
        self.child = child
        self.preferences = child.preferences
    
    def get_difficulty_adjustment(self):
        """Calculate if difficulty should be adjusted"""
        # Get recent progress
        progress_list = Progress.get_by_child(self.mongo, self.child.id)
        recent_progress = [p for p in progress_list][-5:]  # Last 5 lessons
        
        if not recent_progress:
            return 0  # No adjustment needed
        
        # Calculate success rate
        completed = len([p for p in recent_progress if p.status == 'completed'])
        success_rate = completed / len(recent_progress)
        
        # Calculate average completion time vs expected
        avg_attempts = sum(p.attempts for p in recent_progress) / len(recent_progress)
        
        # Determine adjustment
        if success_rate >= 0.8 and avg_attempts <= 1.5:
            return 1  # Increase difficulty
        elif success_rate < 0.4 or avg_attempts > 3:
            return -1  # Decrease difficulty
        
        return 0  # No change
    
    def get_recommended_lessons(self, limit=5):
        """Get personalized lesson recommendations"""
        all_lessons = Lesson.get_all(self.mongo)
        progress_list = Progress.get_by_child(self.mongo, self.child.id)
        
        completed_ids = {p.lesson_id for p in progress_list if p.status == 'completed'}
        in_progress_ids = {p.lesson_id for p in progress_list if p.status == 'in_progress'}
        
        # Get difficulty adjustment
        difficulty_adj = self.get_difficulty_adjustment()
        target_difficulty = max(1, min(5, self.child.level + difficulty_adj))
        
        recommendations = []
        
        # Priority 1: In-progress lessons
        for lesson in all_lessons:
            if lesson.id in in_progress_ids:
                recommendations.append({
                    'lesson': lesson,
                    'priority': 1,
                    'reason': 'Continue where you left off!'
                })
        
        # Priority 2: New lessons at appropriate difficulty
        for lesson in all_lessons:
            if lesson.id not in completed_ids and lesson.id not in in_progress_ids:
                if lesson.difficulty <= target_difficulty:
                    recommendations.append({
                        'lesson': lesson,
                        'priority': 2,
                        'reason': 'Perfect for your level!'
                    })
        
        # Priority 3: Review completed lessons
        if len(recommendations) < limit:
            for lesson in all_lessons:
                if lesson.id in completed_ids:
                    recommendations.append({
                        'lesson': lesson,
                        'priority': 3,
                        'reason': 'Practice makes perfect!'
                    })
        
        # Sort by priority and limit
        recommendations.sort(key=lambda x: x['priority'])
        return recommendations[:limit]
    
    def get_proactive_prompts(self):
        """Generate proactive suggestions based on context"""
        prompts = []
        current_hour = datetime.now().hour
        
        # Time-based suggestions
        if 7 <= current_hour <= 9:
            prompts.append({
                'type': 'routine',
                'message': "Good morning! Time for your morning routine. Would you like to practice brushing teeth?",
                'action': 'lesson',
                'lesson_category': 'hygiene'
            })
        elif 12 <= current_hour <= 13:
            prompts.append({
                'type': 'routine',
                'message': "It's lunch time! Remember to wash your hands before eating.",
                'action': 'reminder',
                'lesson_category': 'hygiene'
            })
        elif 18 <= current_hour <= 20:
            prompts.append({
                'type': 'routine',
                'message': "Evening time! Want to organize your backpack for tomorrow?",
                'action': 'lesson',
                'lesson_category': 'self_care'
            })
        elif current_hour >= 20:
            prompts.append({
                'type': 'routine',
                'message': "Getting close to bedtime. Let's do some calming breaths together!",
                'action': 'lesson',
                'lesson_category': 'emotional_regulation'
            })
        
        # Progress-based suggestions
        completed_count = Progress.get_completed_count(self.mongo, self.child.id)
        
        if completed_count > 0 and completed_count % 5 == 0:
            prompts.append({
                'type': 'celebration',
                'message': f"Amazing! You've completed {completed_count} lessons! 🎉 Want to try something new?",
                'action': 'recommend'
            })
        
        # Streak-based
        if self.child.current_streak >= 3:
            prompts.append({
                'type': 'motivation',
                'message': f"Wow! You're on a {self.child.current_streak} day streak! Keep it up! ⭐",
                'action': 'encourage'
            })
        
        # Check for incomplete lessons
        progress_list = Progress.get_by_child(self.mongo, self.child.id)
        in_progress = [p for p in progress_list if p.status == 'in_progress']
        
        if in_progress:
            lesson = Lesson.get_by_id(self.mongo, in_progress[0].lesson_id)
            if lesson:
                prompts.append({
                    'type': 'continuation',
                    'message': f"You were working on '{lesson.title}'. Want to finish it?",
                    'action': 'continue',
                    'lesson_id': lesson.id
                })
        
        return prompts
    
    def get_suggestions(self):
        """Get quick action suggestions"""
        suggestions = []
        
        # Get recommended lessons
        recommendations = self.get_recommended_lessons(3)
        for rec in recommendations:
            suggestions.append({
                'text': rec['lesson'].title,
                'type': 'lesson',
                'id': rec['lesson'].id
            })
        
        # Add activity suggestions
        suggestions.extend([
            {'text': 'Play a game', 'type': 'game'},
            {'text': 'Practice calming', 'type': 'breathing'},
            {'text': 'Check my progress', 'type': 'progress'}
        ])
        
        return suggestions[:6]
    
    def adapt_lesson_presentation(self, lesson, progress):
        """Adapt how a lesson is presented based on child's needs"""
        adaptations = {
            'pace': self.preferences.get('voice_speed', 'normal'),
            'visual_aids': self.preferences.get('visual_aids', True),
            'sound_effects': self.preferences.get('sound_effects', True),
            'break_reminders': self.preferences.get('break_reminders', True),
            'step_complexity': 'simplified' if progress.attempts > 2 else 'normal'
        }
        
        # Check child's disabilities for specific adaptations
        disabilities = self.child.disabilities
        
        if 'autism' in disabilities:
            adaptations['transition_warnings'] = True
            adaptations['clear_expectations'] = True
            adaptations['visual_schedule'] = True
        
        if 'adhd' in disabilities:
            adaptations['shorter_segments'] = True
            adaptations['movement_breaks'] = True
            adaptations['gamification_boost'] = True
        
        if 'speech_impairment' in disabilities:
            adaptations['alternative_input'] = True
            adaptations['picture_communication'] = True
        
        if 'cognitive_disability' in disabilities:
            adaptations['simplified_language'] = True
            adaptations['extra_repetition'] = True
            adaptations['concrete_examples'] = True
        
        return adaptations