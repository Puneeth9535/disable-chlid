from bson.objectid import ObjectId
from datetime import datetime

class Progress:
    def __init__(self, progress_data):
        self.id = str(progress_data['_id'])
        self.child_id = str(progress_data['child_id'])
        self.lesson_id = str(progress_data['lesson_id'])
        self.status = progress_data.get('status', 'not_started')  # not_started, in_progress, completed
        self.current_step = progress_data.get('current_step', 0)
        self.completion_percentage = progress_data.get('completion_percentage', 0)
        self.attempts = progress_data.get('attempts', 0)
        self.time_spent = progress_data.get('time_spent', 0)  # in seconds
        self.stars_earned = progress_data.get('stars_earned', 0)
        self.started_at = progress_data.get('started_at')
        self.completed_at = progress_data.get('completed_at')
        self.step_completions = progress_data.get('step_completions', [])
    
    @staticmethod
    def create_or_update(mongo, child_id, lesson_id):
        """Get existing progress or create new"""
        progress_data = mongo.db.progress.find_one({
            'child_id': ObjectId(child_id),
            'lesson_id': ObjectId(lesson_id)
        })
        
        if progress_data:
            return Progress(progress_data)
        
        # Create new progress
        new_progress = {
            'child_id': ObjectId(child_id),
            'lesson_id': ObjectId(lesson_id),
            'status': 'not_started',
            'current_step': 0,
            'completion_percentage': 0,
            'attempts': 0,
            'time_spent': 0,
            'stars_earned': 0,
            'started_at': None,
            'completed_at': None,
            'step_completions': []
        }
        
        result = mongo.db.progress.insert_one(new_progress)
        new_progress['_id'] = result.inserted_id
        return Progress(new_progress)
    
    @staticmethod
    def get_by_child(mongo, child_id):
        """Get all progress for a child"""
        progress_list = mongo.db.progress.find({'child_id': ObjectId(child_id)})
        return [Progress(p) for p in progress_list]
    
    @staticmethod
    def get_completed_count(mongo, child_id):
        """Get count of completed lessons"""
        return mongo.db.progress.count_documents({
            'child_id': ObjectId(child_id),
            'status': 'completed'
        })
    
    def start_lesson(self, mongo):
        """Start or resume a lesson"""
        if self.status == 'not_started':
            mongo.db.progress.update_one(
                {'_id': ObjectId(self.id)},
                {
                    '$set': {
                        'status': 'in_progress',
                        'started_at': datetime.utcnow()
                    },
                    '$inc': {'attempts': 1}
                }
            )
            self.status = 'in_progress'
            self.started_at = datetime.utcnow()
            self.attempts += 1
    
    def complete_step(self, mongo, step_number, time_taken, success=True):
        """Mark a step as complete"""
        step_completion = {
            'step': step_number,
            'success': success,
            'time_taken': time_taken,
            'completed_at': datetime.utcnow()
        }
        
        mongo.db.progress.update_one(
            {'_id': ObjectId(self.id)},
            {
                '$push': {'step_completions': step_completion},
                '$set': {'current_step': step_number + 1},
                '$inc': {'time_spent': time_taken}
            }
        )
        
        self.step_completions.append(step_completion)
        self.current_step = step_number + 1
        self.time_spent += time_taken
    
    def complete_lesson(self, mongo, total_steps, stars_earned):
        """Mark lesson as complete"""
        mongo.db.progress.update_one(
            {'_id': ObjectId(self.id)},
            {
                '$set': {
                    'status': 'completed',
                    'completion_percentage': 100,
                    'stars_earned': stars_earned,
                    'completed_at': datetime.utcnow()
                }
            }
        )
        self.status = 'completed'
        self.completion_percentage = 100
        self.stars_earned = stars_earned
        self.completed_at = datetime.utcnow()
    
    def update_completion_percentage(self, mongo, total_steps):
        """Update completion percentage"""
        if total_steps > 0:
            percentage = int((self.current_step / total_steps) * 100)
            mongo.db.progress.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': {'completion_percentage': percentage}}
            )
            self.completion_percentage = percentage
    
    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'lesson_id': self.lesson_id,
            'status': self.status,
            'current_step': self.current_step,
            'completion_percentage': self.completion_percentage,
            'attempts': self.attempts,
            'time_spent': self.time_spent,
            'stars_earned': self.stars_earned
        }