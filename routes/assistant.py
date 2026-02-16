from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from models.child import Child
from models.lesson import Lesson
from services.conversation_engine import ConversationEngine
from services.emotion_detector import EmotionDetector
from services.adaptive_engine import AdaptiveEngine

assistant_bp = Blueprint('assistant', __name__)

@assistant_bp.route('/<child_id>')
@login_required
def chat(child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return redirect(url_for('dashboard.main'))
    
    return render_template('assistant/chat.html', child=child)

@assistant_bp.route('/message', methods=['POST'])
@login_required
def process_message():
    mongo = current_app.config['mongo']
    data = request.json
    
    child_id = data.get('child_id')
    message = data.get('message', '')
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Initialize engines
    conversation = ConversationEngine(child)
    emotion_detector = EmotionDetector()
    adaptive = AdaptiveEngine(mongo, child)
    
    # Detect emotion from message
    emotion = emotion_detector.detect_emotion(message)
    if emotion:
        child.record_emotion(mongo, emotion['emotion'], emotion['intensity'])
    
    # Generate response
    response = conversation.process_message(message, emotion)
    
    # Get proactive suggestions
    suggestions = adaptive.get_suggestions()
    
    return jsonify({
        'success': True,
        'response': response,
        'emotion': emotion,
        'suggestions': suggestions
    })

@assistant_bp.route('/proactive/<child_id>')
@login_required
def get_proactive_prompts(child_id):
    mongo = current_app.config['mongo']
    
    child = Child.get_by_id(mongo, child_id)
    if not child or child.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    adaptive = AdaptiveEngine(mongo, child)
    prompts = adaptive.get_proactive_prompts()
    
    return jsonify({
        'success': True,
        'prompts': prompts
    })