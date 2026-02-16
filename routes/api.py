from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from models.child import Child
from models.progress import Progress
from models.lesson import Lesson
from bson.objectid import ObjectId
from datetime import datetime

api_bp = Blueprint('api', __name__)

@api_bp.route('/child/<child_id>/stats')
@login_required
def get_child_stats(child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    progress_list = Progress.get_by_child(mongo, child_id)
    completed = Progress.get_completed_count(mongo, child_id)
    
    return jsonify({
        'success': True,
        'stats': {
            'total_stars': child.total_stars,
            'level': child.level,
            'badges': child.badges,
            'completed_lessons': completed,
            'in_progress': len([p for p in progress_list if p.status == 'in_progress']),
            'streak': child.current_streak
        }
    })

@api_bp.route('/child/<child_id>/emotion', methods=['POST'])
@login_required
def record_emotion(child_id):
    mongo = current_app.config['mongo']
    data = request.json
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    emotion = data.get('emotion')
    intensity = data.get('intensity', 5)
    
    child.record_emotion(mongo, emotion, intensity)
    
    return jsonify({'success': True})

@api_bp.route('/child/<child_id>/engagement', methods=['POST'])
@login_required
def record_engagement(child_id):
    mongo = current_app.config['mongo']
    data = request.json
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    score = data.get('score')
    lesson_id = data.get('lesson_id')
    
    child.record_engagement(mongo, score, lesson_id)
    
    return jsonify({'success': True})

@api_bp.route('/lessons/recommended/<child_id>')
@login_required
def get_recommendations(child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Get child's progress
    progress_list = Progress.get_by_child(mongo, child_id)
    completed_ids = [p.lesson_id for p in progress_list if p.status == 'completed']
    in_progress_ids = [p.lesson_id for p in progress_list if p.status == 'in_progress']
    
    # Get all lessons
    all_lessons = Lesson.get_all(mongo)
    
    recommendations = []
    
    # First, add in-progress lessons
    for lesson in all_lessons:
        if lesson.id in in_progress_ids:
            recommendations.append({
                'lesson': lesson.to_dict(),
                'reason': 'Continue where you left off!',
                'priority': 1
            })
    
    # Then add new lessons matching child's level
    for lesson in all_lessons:
        if lesson.id not in completed_ids and lesson.id not in in_progress_ids:
            if lesson.difficulty <= child.level:
                recommendations.append({
                    'lesson': lesson.to_dict(),
                    'reason': 'Perfect for your level!',
                    'priority': 2
                })
    
    # Sort by priority
    recommendations.sort(key=lambda x: x['priority'])
    
    return jsonify({
        'success': True,
        'recommendations': recommendations[:5]
    })

@api_bp.route('/progress/summary/<child_id>')
@login_required
def get_progress_summary(child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    progress_list = Progress.get_by_child(mongo, child_id)
    
    # Group by category
    category_summary = {}
    for prog in progress_list:
        lesson = Lesson.get_by_id(mongo, prog.lesson_id)
        if lesson:
            if lesson.category not in category_summary:
                category_summary[lesson.category] = {
                    'total': 0,
                    'completed': 0,
                    'avg_completion': 0,
                    'total_time': 0
                }
            category_summary[lesson.category]['total'] += 1
            if prog.status == 'completed':
                category_summary[lesson.category]['completed'] += 1
            category_summary[lesson.category]['total_time'] += prog.time_spent
    
    # Calculate averages
    for cat in category_summary:
        if category_summary[cat]['total'] > 0:
            category_summary[cat]['avg_completion'] = (
                category_summary[cat]['completed'] / category_summary[cat]['total']
            ) * 100
    
    return jsonify({
        'success': True,
        'summary': category_summary,
        'overall': {
            'total_lessons': len(progress_list),
            'completed': len([p for p in progress_list if p.status == 'completed']),
            'total_stars': child.total_stars,
            'level': child.level
        }
    })