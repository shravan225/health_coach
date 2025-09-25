from flask import Flask, render_template, request, jsonify, session
import uuid
import json
from datetime import datetime, timedelta
from core.health_coach import HealthCoach
from data.in_memory_storage import UserStorage

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change in production

# Initialize components
user_storage = UserStorage()
health_coach = HealthCoach()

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
    
    # Store health data
    user_storage.save_health_data(user_id, data_type, data)
    
    # Get recommendations
    recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
    
    return jsonify({
        'status': 'data_received',
        'recommendations': recommendations
    })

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
    
    recommendations = health_coach.get_daily_recommendations(user_id, user_storage)
    return jsonify(recommendations)

@app.route('/api/progress', methods=['GET'])
def get_progress():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    progress = health_coach.get_progress_summary(user_id, user_storage)
    return jsonify(progress)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)