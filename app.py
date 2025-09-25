from flask import Flask, render_template, request, jsonify, session, send_from_directory
import uuid
import json
import os
import secrets
from datetime import datetime, timedelta
from core.health_coach import HealthCoach
from data.in_memory_storage import UserStorage
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'health-coach-dev-key-2024-change-in-production')

# Initialize components
user_storage = UserStorage()
health_coach = HealthCoach()

# Serve static files
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/setup', methods=['POST'])
def setup_profile():
    data = request.json
    user_id = str(uuid.uuid4())
    
    user_profile = {
        'user_id': user_id,
        'age': data.get('age'),
        'weight': data.get('weight'),
        'height': data.get('height'),
        'goals': data.get('goals', []),
        'preferences': data.get('preferences', {}),
        'restrictions': data.get('restrictions', []),
        'created_at': datetime.now().isoformat()
    }
    
    user_storage.save_user(user_id, user_profile)
    session['user_id'] = user_id
    
    return jsonify({'user_id': user_id, 'status': 'success'})

@app.route('/api/health-data', methods=['POST'])
def receive_health_data():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    data = request.json
    data_type = data.get('type')
    
    # Store health data with proper formatting
    if data_type == 'activity':
        health_data = {
            'steps': data.get('steps', 0),
            'exercise_minutes': data.get('exercise_minutes', 0),
            'timestamp': datetime.now().isoformat()
        }
        user_storage.save_health_data(user_id, 'activity', health_data)
        
    elif data_type == 'nutrition':
        health_data = {
            'calories': data.get('calories', 0),
            'food_journal': data.get('food_journal', ''),
            'timestamp': datetime.now().isoformat()
        }
        user_storage.save_health_data(user_id, 'nutrition', health_data)
        
    elif data_type == 'sleep':
        health_data = {
            'duration_hours': data.get('duration_hours', 0),
            'quality': data.get('quality', 5),
            'timestamp': datetime.now().isoformat()
        }
        user_storage.save_health_data(user_id, 'sleep', health_data)
        
    elif data_type == 'journal':
        # Journal entries are handled by the separate journal endpoint
        return jsonify({'error': 'Use /api/journal endpoint for journal entries'}), 400
    
    else:
        return jsonify({'error': f'Unknown data type: {data_type}'}), 400
    
    # Get recommendations
    recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
    
    return jsonify({
        'status': 'data_received',
        'recommendations': recommendations
    })

@app.route('/api/journal', methods=['POST'])
def process_journal_entry():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    data = request.json
    journal_text = data.get('text', '')
    
    if not journal_text.strip():
        return jsonify({'error': 'Journal text is required'}), 400
    
    # Analyze journal text
    from ml_models.text_analyzer import TextAnalyzer
    analyzer = TextAnalyzer()
    
    try:
        journal_analysis = analyzer.analyze_journal_entry(journal_text)
        metrics = analyzer.extract_health_metrics(journal_text)
        
        # Combine analysis and metrics
        journal_data = {
            'text': journal_text,
            'analysis': journal_analysis,
            'extracted_metrics': metrics,
            'timestamp': datetime.now().isoformat()
        }
        
        user_storage.save_health_data(user_id, 'journal', journal_data)
        
        # Also save as stress data if mood/stress info is detected
        if journal_analysis.get('stress_level', 0) > 0 or journal_analysis.get('mood_score', 0) > 0:
            stress_data = {
                'mood_score': journal_analysis.get('mood_score', 5),
                'stress_level': journal_analysis.get('stress_level', 5),
                'source': 'journal',
                'timestamp': datetime.now().isoformat()
            }
            user_storage.save_health_data(user_id, 'stress', stress_data)
        
        recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
        
        return jsonify({
            'analysis': journal_analysis,
            'extracted_metrics': metrics,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-image', methods=['POST'])
def analyze_food_image():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    image_file = request.files['image']
    # In a real implementation, you would process the image here
    # For demo, we'll simulate food detection
    from ml_models.image_processor import ImageProcessor
    processor = ImageProcessor()
    
    try:
        food_analysis = processor.analyze_food_image(image_file)
        user_storage.save_health_data(user_id, 'food_image', food_analysis)
        
        recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
        
        return jsonify({
            'analysis': food_analysis,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/audio-checkin', methods=['POST'])
def process_audio_checkin():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio provided'}), 400
    
    audio_file = request.files['audio']
    from ml_models.audio_processor import AudioProcessor
    
    try:
        processor = AudioProcessor()
        mood_analysis = processor.analyze_mood(audio_file)
        
        # Save as stress/mood data
        stress_data = {
            'mood_score': mood_analysis.get('mood_score', 5),
            'stress_level': mood_analysis.get('stress_level', 5),
            'energy_level': mood_analysis.get('energy_level', 5),
            'source': 'audio',
            'timestamp': datetime.now().isoformat()
        }
        user_storage.save_health_data(user_id, 'stress', stress_data)
        user_storage.save_health_data(user_id, 'audio_mood', mood_analysis)
        
        recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
        
        return jsonify({
            'mood_analysis': mood_analysis,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    try:
        recommendations = health_coach.get_daily_recommendations(user_id, user_storage)
        return jsonify(recommendations)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/progress', methods=['GET'])
def get_progress():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    try:
        progress = health_coach.get_progress_summary(user_id, user_storage)
        return jsonify(progress)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user-data', methods=['GET'])
def get_user_data():
    """Get all user data for debugging purposes"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    user_profile = user_storage.get_user(user_id)
    health_data = user_storage.get_health_history(user_id, days=30)
    
    return jsonify({
        'profile': user_profile,
        'health_data': health_data,
        'data_count': len(health_data)
    })

@app.route('/api/reset-data', methods=['POST'])
def reset_user_data():
    """Reset user data (for testing purposes)"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    user_storage.delete_user_data(user_id)
    session.pop('user_id', None)
    
    return jsonify({'status': 'data_reset', 'message': 'All user data has been reset'})

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'users_count': len(user_storage.users),
        'version': '1.0.0'
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Method not allowed'}), 405

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    print("Starting AI Health Coach Server...")
    print("Available endpoints:")
    print("  GET  / - Main application")
    print("  POST /api/setup - Setup user profile")
    print("  POST /api/health-data - Submit health data")
    print("  POST /api/journal - Submit journal entry")
    print("  POST /api/analyze-image - Analyze food image")
    print("  POST /api/audio-checkin - Process audio check-in")
    print("  GET  /api/recommendations - Get recommendations")
    print("  GET  /api/progress - Get progress summary")
    print("  GET  /api/health - Health check")
    
    app.run(debug=True, host='0.0.0.0', port=5000)