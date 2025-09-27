from flask import Flask, render_template, request, jsonify, session, send_from_directory
import uuid
import json
import os
import time
import requests
from datetime import datetime, timedelta
from core.health_coach import HealthCoach
from data.in_memory_storage import UserStorage
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'health-coach-dev-key-2024-change-in-production')
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False

# Initialize components
user_storage = UserStorage()
health_coach = HealthCoach()

# Gemini API configuration
GEMINI_API_KEY = "AIzaSyB9ByiX3pUY7GwQf0VMYQeW6dcrqOBDhbg"

class GeminiAIClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.last_request_time = 0
        self.min_interval = 1.0  # seconds between requests
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Pre-defined responses for fallback
        self.fallback_responses = {
            'stress': """I understand you're dealing with stress. Here are some evidence-based techniques:

🔹 **Immediate Relief:**
- 4-7-8 breathing: Inhale 4s, hold 7s, exhale 8s
- 5-minute walk outside
- Progressive muscle relaxation

🔹 **Daily Practices:**
- 10-minute mindfulness meditation
- Regular physical activity
- Digital detox periods
- Consistent sleep schedule

🔹 **Long-term Strategies:**
- Time management techniques
- Setting healthy boundaries
- Building support networks
- Professional counseling if needed

What type of stress are you experiencing most?""",

            'exercise': """Great initiative! Let's create a sustainable exercise plan:

🏃 **Beginner-Friendly Routine:**
- **Cardio:** 150 mins/week moderate (brisk walking, cycling)
- **Strength:** 2x/week (bodyweight exercises, resistance bands)
- **Flexibility:** Daily stretching + 2x/week yoga

📅 **Sample Weekly Plan:**
- Mon: 30-min walk + bodyweight circuit
- Wed: 30-min cycling + core exercises  
- Fri: 30-min walk + full-body stretching
- Weekend: Active recovery (hiking, swimming)

💡 **Key Principles:**
- Start slow and progress gradually
- Focus on consistency over intensity
- Listen to your body's signals
- Make it enjoyable!

What's your current fitness level?""",

            'sleep': """Quality sleep is foundational to health! Here's a better sleep framework:

🌙 **Evening Wind-Down (1-2 hours before bed):**
- Dim lights, no screens (blue light filters if needed)
- Relaxing activities: reading, gentle music, meditation
- Avoid heavy meals, caffeine, and alcohol

🛏️ **Sleep Environment Optimization:**
- Temperature: 18-20°C (65-68°F)
- Complete darkness (blackout curtains)
- Quiet space (white noise if needed)
- Comfortable, supportive mattress

⏰ **Consistent Schedule:**
- Same bedtime/wake time (±30 mins) even weekends
- 7-9 hours quality sleep target
- Morning sunlight exposure to regulate rhythm

What's your biggest sleep challenge currently?""",

            'nutrition': """Balanced nutrition made simple:

🥗 **Plate Method Guide:**
- 50% colorful vegetables/fruits
- 25% lean protein (chicken, fish, legumes)
- 25% whole grains (quinoa, brown rice, oats)
- Healthy fats (avocado, nuts, olive oil)

💧 **Hydration Focus:**
- 8-10 glasses water daily
- Herbal teas, infused waters
- Limit sugary drinks

🍽️ **Eating Habits:**
- Mindful eating without distractions
- Regular meal timing
- Balanced snacks (fruit + nuts, yogurt)
- Cook at home when possible

What are your current eating patterns like?""",

            'default': """I'm here to support your health journey! I specialize in:

• **Exercise Planning** - personalized workout routines
• **Nutrition Guidance** - balanced meal strategies  
• **Stress Management** - evidence-based techniques
• **Sleep Optimization** - better rest solutions
• **Lifestyle Habits** - sustainable health changes

I provide science-backed advice tailored to your needs. What would you like to focus on today?"""
        }

    def get_fallback_response(self, user_message):
        """Get a pre-defined response based on keywords"""
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ['stress', 'anxious', 'overwhelm', 'worry', 'pressure', 'burnout']):
            return self.fallback_responses['stress']
        elif any(word in message_lower for word in ['exercise', 'workout', 'fitness', 'active', 'walk', 'run', 'gym', 'cardio']):
            return self.fallback_responses['exercise']
        elif any(word in message_lower for word in ['sleep', 'tired', 'rest', 'energy', 'fatigue', 'bed', 'wake', 'insomnia']):
            return self.fallback_responses['sleep']
        elif any(word in message_lower for word in ['diet', 'food', 'eat', 'nutrition', 'meal', 'calorie', 'weight', 'healthy']):
            return self.fallback_responses['nutrition']
        else:
            return self.fallback_responses['default']

    def get_health_coach_response(self, user_message, user_context=None):
        """Get AI response using Gemini API with fallback"""
        
        # Rate limiting
        current_time = time.time()
        if current_time - self.last_request_time < self.min_interval:
            time.sleep(self.min_interval - (current_time - self.last_request_time))
        
        self.last_request_time = time.time()
        
        try:
            # Build context-aware prompt
            system_prompt = """You are an AI Health Coach assistant. Provide helpful, supportive, 
            and scientifically accurate health and wellness advice. Be empathetic, encouraging, 
            and professional. Focus on practical, actionable advice for:
            - Physical activity and exercise
            - Nutrition and healthy eating  
            - Sleep optimization and rest
            - Stress management and mental wellbeing
            - General health and lifestyle improvements
            
            Always remind users to consult healthcare professionals for medical advice.
            Be positive and motivational in your responses. Use bullet points and emojis for readability."""
            
            if user_context:
                context_message = f"User context: {user_context}\n\n"
            else:
                context_message = ""
            
            full_prompt = f"{system_prompt}\n\n{context_message}User question: {user_message}"
            
            # Generate response using Gemini
            response = self.model.generate_content(full_prompt)
            
            if response and response.text:
                return response.text
            else:
                return self.get_fallback_response(user_message)
                
        except Exception as e:
            print(f"Gemini API error: {e}")
            # Return fallback response on error
            return self.get_fallback_response(user_message)

# Initialize Gemini client
gemini_client = GeminiAIClient(GEMINI_API_KEY)

# Serve static files
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    user_id = session.get('user_id')
    if user_id and user_storage.get_user(user_id):
        return jsonify({'authenticated': True, 'user_id': user_id})
    return jsonify({'authenticated': False})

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
    session.permanent = True
    
    print(f"User {user_id} setup completed.")
    
    return jsonify({'user_id': user_id, 'status': 'success'})

@app.route('/api/health-data', methods=['POST'])
def receive_health_data():
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'User not authenticated. Please complete setup first.'}), 401
    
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
        return jsonify({'error': 'User not authenticated. Please complete the setup process first.'}), 401
    
    # Verify user exists in storage
    user_profile = user_storage.get_user(user_id)
    if not user_profile:
        session.pop('user_id', None)
        return jsonify({'error': 'User profile not found. Please setup again.'}), 401
    
    data = request.json
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    try:
        # Get user context for personalized responses
        recent_data = user_storage.get_recent_health_data(user_id)
        
        user_context = None
        if user_profile:
            goals = user_profile.get('goals', [])
            goals_text = ', '.join(goals) if goals else 'general wellness'
            user_context = f"Age: {user_profile.get('age', 'unknown')}, Goals: {goals_text}"
            
            # Add recent activity context if available
            if 'activity' in recent_data:
                steps = recent_data['activity'].get('steps', 0)
                if steps > 0:
                    user_context += f", Recent steps: {steps}"
        
        # Get AI response
        ai_response = gemini_client.get_health_coach_response(message, user_context)
        
        # Store conversation history
        conversation_data = {
            'user_message': message,
            'ai_response': ai_response,
            'timestamp': datetime.now().isoformat(),
            'user_context': user_context
        }
        user_storage.save_health_data(user_id, 'conversation', conversation_data)
        
        return jsonify({
            'response': ai_response,
            'type': 'ai',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Chat endpoint error: {e}")
        return jsonify({
            'response': "I apologize, but I encountered an error. Here's some general advice: " + gemini_client.get_fallback_response(message),
            'type': 'ai'
        })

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
    
    # Return last 10 conversations in reverse order (newest first)
    recent_conversations = conversations[-10:]
    recent_conversations.reverse()
    
    return jsonify({
        'conversations': recent_conversations,
        'total': len(conversations)
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    # Test Gemini connection
    gemini_status = "unknown"
    try:
        test_response = gemini_client.get_health_coach_response("test")
        gemini_status = "available"
    except:
        gemini_status = "unavailable"
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'users_count': len(user_storage.users),
        'gemini_status': gemini_status,
        'version': '2.0.0'
    })

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    print("=" * 60)
    print("🤖 AI Health Coach with Gemini API")
    print("=" * 60)
    print("Available endpoints:")
    print("  GET  / - Main application")
    print("  GET  /api/check-auth - Check authentication")
    print("  POST /api/setup - Setup user profile")
    print("  POST /api/health-data - Submit health data")
    print("  POST /api/chat - Chat with AI Health Coach")
    print("  GET  /api/recommendations - Get recommendations")
    print("  GET  /api/progress - Get progress summary")
    print("  GET  /api/health - Health check")
    print("")
    
    # Test Gemini connection
    print("Testing Gemini API connection...")
    try:
        test_response = gemini_client.get_health_coach_response("Hello")
        print("✅ Gemini API connection successful!")
    except Exception as e:
        print(f"❌ Gemini API connection error: {e}")
        print("💡 Using fallback responses system")
    
    print("")
    print("🚀 Server running on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)