from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from models.child import Child
from models.progress import Progress
from models.lesson import Lesson
from services.gamification import GamificationEngine
from bson.objectid import ObjectId

lessons_bp = Blueprint('lessons', __name__)

@lessons_bp.route('/')
@login_required
def list_lessons():
    mongo = current_app.config['mongo']
    
    # Get all lessons grouped by category
    categories = Lesson.get_categories(mongo)
    lessons_by_category = {}
    
    for cat, info in categories:
        lessons_by_category[cat] = {
            'info': info,
            'lessons': Lesson.get_by_category(mongo, cat)
        }
    
    # Get user's children for selection
    children = Child.get_by_user(mongo, current_user.id)
    
    return render_template('lessons/list.html',
                         lessons_by_category=lessons_by_category,
                         children=children)

@lessons_bp.route('/<lesson_id>')
@login_required
def view_lesson(lesson_id):
    mongo = current_app.config['mongo']
    lesson = Lesson.get_by_id(mongo, lesson_id)
    
    if not lesson:
        flash('Lesson not found.', 'error')
        return redirect(url_for('lessons.list_lessons'))
    
    # Get user's children
    children = Child.get_by_user(mongo, current_user.id)
    
    return render_template('lessons/lesson_detail.html',
                         lesson=lesson,
                         children=children)

@lessons_bp.route('/<lesson_id>/start/<child_id>')
@login_required
def start_lesson(lesson_id, child_id):
    mongo = current_app.config['mongo']
    
    # Verify access
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('lessons.list_lessons'))
    
    lesson = Lesson.get_by_id(mongo, lesson_id)
    if not lesson:
        flash('Lesson not found.', 'error')
        return redirect(url_for('lessons.list_lessons'))
    
    # Get or create progress
    progress = Progress.create_or_update(mongo, child_id, lesson_id)
    progress.start_lesson(mongo)
    
    return render_template('lessons/lesson.html',
                         lesson=lesson,
                         child=child,
                         progress=progress)

@lessons_bp.route('/<lesson_id>/complete-step', methods=['POST'])
@login_required
def complete_step(lesson_id):
    mongo = current_app.config['mongo']
    data = request.json
    
    child_id = data.get('child_id')
    step_number = data.get('step_number')
    time_taken = data.get('time_taken', 0)
    
    # Verify access
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'success': False, 'error': 'Access denied'}), 403
    
    lesson = Lesson.get_by_id(mongo, lesson_id)
    progress = Progress.create_or_update(mongo, child_id, lesson_id)
    
    # Complete the step
    progress.complete_step(mongo, step_number, time_taken)
    progress.update_completion_percentage(mongo, lesson.get_total_steps())
    
    # Check if lesson is complete
    is_complete = progress.current_step >= lesson.get_total_steps()
    
    if is_complete:
        stars = lesson.rewards.get('stars', 5)
        badge = lesson.rewards.get('badge', '')
        
        progress.complete_lesson(mongo, lesson.get_total_steps(), stars)
        child.add_stars(mongo, stars)
        if badge:
            child.add_badge(mongo, badge)
        
        # Check for gamification badges
        gamification = GamificationEngine(mongo, child)
        completed_lessons = Progress.get_completed_count(mongo, child_id)
        stats = {
            'completed_lessons': completed_lessons,
            'total_stars': child.total_stars,
            'streak': child.current_streak
        }
        new_badges = gamification.check_badges(stats)
    
    return jsonify({
        'success': True,
        'is_complete': is_complete,
        'progress': progress.to_dict(),
        'child': child.to_dict() if is_complete else None
    })

@lessons_bp.route('/games')
@login_required
def games():
    mongo = current_app.config['mongo']
    children = Child.get_by_user(mongo, current_user.id)
    
    games_list = [
        {
            'id': 'emotion-match',
            'title': 'Emotion Match',
            'description': 'Match the emotions to the faces!',
            'icon': 'https://img.icons8.com/fluency/96/happy.png',
            'category': 'emotional_regulation'
        },
        {
            'id': 'routine-sequence',
            'title': 'Routine Builder',
            'description': 'Put the daily routine steps in order!',
            'icon': 'https://img.icons8.com/fluency/96/timeline.png',
            'category': 'self_care'
        },
        {
            'id': 'social-stories',
            'title': 'Social Stories',
            'description': 'Interactive stories about social situations!',
            'icon': 'https://img.icons8.com/fluency/96/book-reading.png',
            'category': 'social_skills'
        },
        {
            'id': 'calm-breathing',
            'title': 'Calm Breathing',
            'description': 'Practice breathing exercises with fun animations!',
            'icon': 'https://img.icons8.com/fluency/96/wind.png',
            'category': 'emotional_regulation'
        }
    ]
    
    return render_template('lessons/games.html',
                         games=games_list,
                         children=children)

@lessons_bp.route('/game/<game_id>/<child_id>')
@login_required
def play_game(game_id, child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('lessons.games'))
    
    # Award stars for playing a game
    child.add_stars(mongo, 2)
    
    # Check for gamification badges
    gamification = GamificationEngine(mongo, child)
    completed_lessons = Progress.get_completed_count(mongo, child_id)
    stats = {
        'completed_lessons': completed_lessons,
        'total_stars': child.total_stars,
        'streak': child.current_streak
    }
    gamification.check_badges(stats)
    
    return render_template('lessons/game.html',
                         game_id=game_id,
                         child=child)