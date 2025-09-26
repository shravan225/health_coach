from flask import Flask, render_template, request, jsonify, session, send_from_directory
import uuid
import json
import os
import secrets
import requests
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

# ChatGPT API configuration
CHATGPT_API_KEY = os.getenv('CHATGPT_API_KEY')
CHATGPT_API_URL = "https://api.openai.com/v1/chat/completions"

class ChatGPTClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def get_health_coach_response(self, user_message, user_context=None):
        """Get AI response from ChatGPT with health coaching context"""
        
        system_prompt = """You are an AI Health Coach assistant. Your role is to provide helpful, 
        supportive, and scientifically accurate health and wellness advice. Be empathetic, 
        encouraging, and professional. Focus on:
        
        - Physical activity and exercise recommendations
        - Nutrition and healthy eating habits
        - Sleep optimization and rest
        - Stress management and mental wellbeing
        - General health and lifestyle improvements
        
        Always remind users to consult healthcare professionals for medical advice.
        Be positive and motivational in your responses."""
        
        if user_context:
            context_message = f"User context: {user_context}. "
        else:
            context_message = ""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"{context_message}User question: {user_message}"}
        ]
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(CHATGPT_API_URL, headers=self.headers, json=payload)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"I apologize, but I'm having trouble connecting right now. Please try again later. Error: {str(e)}"

# Initialize ChatGPT client
chatgpt_client = ChatGPTClient(CHATGPT_API_KEY) if CHATGPT_API_KEY else None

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
        
    else:
        return jsonify({'error': f'Unknown data type: {data_type}'}), 400
    
    # Get recommendations
    recommendations = health_coach.analyze_and_recommend(user_id, user_storage)
    
    return jsonify({
        'status': 'data_received',
        'recommendations': recommendations
    })

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """Chat endpoint for AI health coach conversations"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    data = request.json
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    if not chatgpt_client:
        return jsonify({
            'response': 'Chat feature is currently unavailable. Please check your API configuration.',
            'type': 'error'
        })
    
    try:
        # Get user context for personalized responses
        user_profile = user_storage.get_user(user_id)
        recent_data = user_storage.get_recent_health_data(user_id)
        
        user_context = None
        if user_profile:
            user_context = f"User is {user_profile.get('age', 'unknown')} years old, goals: {', '.join(user_profile.get('goals', []))}"
        
        # Get AI response
        ai_response = chatgpt_client.get_health_coach_response(message, user_context)
        
        # Store conversation history
        conversation_data = {
            'user_message': message,
            'ai_response': ai_response,
            'timestamp': datetime.now().isoformat()
        }
        user_storage.save_health_data(user_id, 'conversation', conversation_data)
        
        return jsonify({
            'response': ai_response,
            'type': 'ai',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'response': f"I apologize, but I encountered an error: {str(e)}",
            'type': 'error'
        })

@app.route('/api/analyze-image', methods=['POST'])
def analyze_food_image():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    image_file = request.files['image']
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

@app.route('/api/conversation-history', methods=['GET'])
def get_conversation_history():
    """Get conversation history for the chat interface"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not authenticated'}), 401
    
    history = user_storage.get_health_history(user_id)
    conversations = [entry for entry in history if entry.get('type') == 'conversation']
    
    return jsonify({
        'conversations': conversations[-10:],  # Last 10 conversations
        'total': len(conversations)
    })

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
    chatgpt_status = "available" if chatgpt_client and CHATGPT_API_KEY else "unavailable"
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'users_count': len(user_storage.users),
        'chatgpt_status': chatgpt_status,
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
    print("  POST /api/chat - Chat with AI Health Coach")
    print("  POST /api/analyze-image - Analyze food image")
    print("  POST /api/audio-checkin - Process audio check-in")
    print("  GET  /api/recommendations - Get recommendations")
    print("  GET  /api/progress - Get progress summary")
    print("  GET  /api/conversation-history - Get chat history")
    print("  GET  /api/health - Health check")
    
    if not CHATGPT_API_KEY:
        print("⚠️  ChatGPT API key not found. Chat feature will be disabled.")
        print("   Set CHATGPT_API_KEY environment variable to enable AI chat.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)