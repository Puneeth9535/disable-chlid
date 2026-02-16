from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from models.child import Child
from models.progress import Progress
from models.lesson import Lesson
from bson.objectid import ObjectId
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def main():
    mongo = current_app.config['mongo']
    children = Child.get_by_user(mongo, current_user.id)
    
    # Get statistics for dashboard
    stats = {
        'total_children': len(children),
        'total_lessons': mongo.db.lessons.count_documents({}),
        'categories': Lesson.get_categories(mongo)
    }
    
    # Get recent activity
    recent_progress = []
    for child in children:
        progress_list = Progress.get_by_child(mongo, child.id)
        for prog in progress_list[-5:]:  # Last 5 activities
            lesson = Lesson.get_by_id(mongo, prog.lesson_id)
            if lesson:
                recent_progress.append({
                    'child': child,
                    'lesson': lesson,
                    'progress': prog
                })
    
    return render_template('dashboard/main.html', 
                         children=children, 
                         stats=stats,
                         recent_progress=recent_progress[-10:])

@dashboard_bp.route('/child/add', methods=['GET', 'POST'])
@login_required
def add_child():
    mongo = current_app.config['mongo']
    
    if request.method == 'POST':
        name = request.form.get('name')
        age = int(request.form.get('age', 0))
        disabilities = request.form.getlist('disabilities')
        
        if name and age > 0:
            child = Child.create(mongo, current_user.id, name, age, disabilities)
            flash(f'{name} has been added! 🎉', 'success')
            return redirect(url_for('dashboard.main'))
        else:
            flash('Please fill in all required fields.', 'error')
    
    return render_template('dashboard/add_child.html')

@dashboard_bp.route('/child/<child_id>')
@login_required
def child_profile(child_id):
    mongo = current_app.config['mongo']
    child = Child.get_by_id(mongo, child_id)
    
    if not child or child.user_id != current_user.id:
        flash('Child not found.', 'error')
        return redirect(url_for('dashboard.main'))
    
    # Get progress data
    progress_list = Progress.get_by_child(mongo, child_id)
    completed_lessons = Progress.get_completed_count(mongo, child_id)
    
    # Get lesson details for progress
    progress_with_lessons = []
    for prog in progress_list:
        lesson = Lesson.get_by_id(mongo, prog.lesson_id)
        if lesson:
            progress_with_lessons.append({
                'progress': prog,
                'lesson': lesson
            })
    
    # Calculate statistics
    total_time = sum(p.time_spent for p in progress_list)
    avg_completion = sum(p.completion_percentage for p in progress_list) / len(progress_list) if progress_list else 0
    
    stats = {
        'completed_lessons': completed_lessons,
        'total_time': total_time,
        'avg_completion': avg_completion,
        'total_stars': child.total_stars,
        'badges_count': len(child.badges),
        'level': child.level
    }
    
    return render_template('dashboard/child_profile.html',
                         child=child,
                         progress_list=progress_with_lessons,
                         stats=stats)

@dashboard_bp.route('/child/<child_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_child(child_id):
    mongo = current_app.config['mongo']
    child = Child.get_by_id(mongo, child_id)
    
    if not child or child.user_id != current_user.id:
        flash('Child not found.', 'error')
        return redirect(url_for('dashboard.main'))
    
    if request.method == 'POST':
        updates = {
            'name': request.form.get('name'),
            'age': int(request.form.get('age', child.age)),
            'disabilities': request.form.getlist('disabilities'),
            'avatar': request.form.get('avatar', child.avatar)
        }
        
        mongo.db.children.update_one(
            {'_id': ObjectId(child_id)},
            {'\$set': updates}
        )
        
        flash('Profile updated successfully! ✨', 'success')
        return redirect(url_for('dashboard.child_profile', child_id=child_id))
    
    return render_template('dashboard/edit_child.html', child=child)

@dashboard_bp.route('/child/<child_id>/preferences', methods=['GET', 'POST'])
@login_required
def child_preferences(child_id):
    mongo = current_app.config['mongo']
    child = Child.get_by_id(mongo, child_id)
    
    if not child or child.user_id != current_user.id:
        flash('Child not found.', 'error')
        return redirect(url_for('dashboard.main'))
    
    if request.method == 'POST':
        preferences = {
            'voice_speed': request.form.get('voice_speed', 'normal'),
            'visual_aids': request.form.get('visual_aids') == 'on',
            'sound_effects': request.form.get('sound_effects') == 'on',
            'difficulty_level': int(request.form.get('difficulty_level', 1)),
            'session_duration': int(request.form.get('session_duration', 15)),
            'break_reminders': request.form.get('break_reminders') == 'on'
        }
        
        child.update_preferences(mongo, preferences)
        flash('Preferences updated! 🎯', 'success')
        return redirect(url_for('dashboard.child_profile', child_id=child_id))
    
    return render_template('dashboard/preferences.html', child=child)

@dashboard_bp.route('/progress/<child_id>')
@login_required
def progress_report(child_id):
    mongo = current_app.config['mongo']
    child = Child.get_by_id(mongo, child_id)
    
    if not child or child.user_id != current_user.id:
        flash('Child not found.', 'error')
        return redirect(url_for('dashboard.main'))
    
    # Get detailed progress data
    progress_list = Progress.get_by_child(mongo, child_id)
    
    # Group by category
    category_progress = {}
    for prog in progress_list:
        lesson = Lesson.get_by_id(mongo, prog.lesson_id)
        if lesson:
            if lesson.category not in category_progress:
                category_progress[lesson.category] = {
                    'total': 0,
                    'completed': 0,
                    'lessons': []
                }
            category_progress[lesson.category]['total'] += 1
            if prog.status == 'completed':
                category_progress[lesson.category]['completed'] += 1
            category_progress[lesson.category]['lessons'].append({
                'lesson': lesson,
                'progress': prog
            })
    
    # Get emotion history (last 30 days)
    child_data = mongo.db.children.find_one({'_id': ObjectId(child_id)})
    emotion_history = child_data.get('emotion_history', [])[-30:]
    engagement_scores = child_data.get('engagement_scores', [])[-30:]
    
    return render_template('dashboard/progress.html',
                         child=child,
                         category_progress=category_progress,
                         emotion_history=emotion_history,
                         engagement_scores=engagement_scores)

@dashboard_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    mongo = current_app.config['mongo']
    
    if request.method == 'POST':
        settings = {
            'notifications': request.form.get('notifications') == 'on',
            'sound_effects': request.form.get('sound_effects') == 'on',
            'voice_speed': request.form.get('voice_speed', 'normal'),
            'theme': request.form.get('theme', 'light')
        }
        
        current_user.update_settings(mongo, settings)
        flash('Settings saved! ⚙️', 'success')
        return redirect(url_for('dashboard.settings'))
    
    return render_template('dashboard/settings.html')