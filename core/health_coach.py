from datetime import datetime, timedelta
from ml_models.multimodal_model import MultimodalHealthModel
import random

class HealthCoach:
    def __init__(self):
        self.multimodal_model = MultimodalHealthModel()
        self.recommendation_templates = {
            'activity': [
                "Great job on staying active! Consider adding some variety to your routine today.",
                "Time for some movement! A 15-minute walk can boost your energy and mood.",
                "Your activity levels look good. Maybe try a new exercise to keep things interesting!",
                "Consistency is key! Even short activity breaks throughout the day add up."
            ],
            'nutrition': [
                "Your nutrition choices matter! Remember to include colorful vegetables in your meals.",
                "Hydration is important! Drink water throughout the day for optimal health.",
                "Balanced eating supports all your health goals. Keep up the good habits!",
                "Consider meal prepping to make healthy eating easier during busy days."
            ],
            'sleep': [
                "Quality sleep is foundational. Your consistent rest patterns are paying off!",
                "Good sleep supports recovery and mental clarity. Maintain your healthy routine.",
                "Rest is productive! Your body repairs itself during quality sleep time.",
                "Consider a relaxing pre-bed routine to enhance your sleep quality."
            ],
            'stress': [
                "You're managing stress well! Continue your mindfulness practices.",
                "Stress management is a skill. Your consistent efforts are building resilience.",
                "Balance is key! Remember to take breaks and practice self-care.",
                "Your stress management strategies are effective. Keep listening to your needs."
            ]
        }
    
    def analyze_and_recommend(self, user_id, user_storage):
        """Analyze user data and provide recommendations"""
        user_data = user_storage.get_recent_health_data(user_id)
        profile = user_storage.get_user(user_id)
        
        if not user_data:
            return self._get_default_recommendations(profile)
        
        # Fuse multimodal data
        health_insights = self.multimodal_model.fuse_data(user_data)
        
        # Generate personalized recommendations
        recommendations = self._generate_recommendations(health_insights, user_data, profile)
        
        return {
            'health_insights': health_insights,
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_daily_recommendations(self, user_id, user_storage):
        """Get daily health recommendations"""
        profile = user_storage.get_user(user_id)
        user_data = user_storage.get_recent_health_data(user_id)
        
        if not profile:
            return {'error': 'User profile not found'}
        
        goals = profile.get('goals', [])
        
        # Generate daily plan based on goals and recent data
        daily_plan = self._create_daily_plan(goals, user_data)
        
        return {
            'daily_plan': daily_plan,
            'goals': goals,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_progress_summary(self, user_id, user_storage):
        """Get weekly progress summary"""
        user_data = user_storage.get_health_history(user_id)
        profile = user_storage.get_user(user_id)
        
        if not user_data:
            return {'message': 'Start tracking your health data to see progress insights!'}
        
        # Calculate weekly trends
        trends = self._calculate_trends(user_data)
        
        return {
            'weekly_trends': trends,
            'achievements': self._identify_achievements(user_data, profile),
            'improvement_areas': self._identify_improvement_areas(user_data, profile),
            'timestamp': datetime.now().isoformat()
        }
    
    def _generate_recommendations(self, insights, user_data, profile):
        """Generate personalized recommendations"""
        recommendations = []
        health_score = insights.get('health_score', 50)
        
        # Activity recommendations
        if health_score < 70 or 'activity' not in user_data or user_data['activity'].get('steps', 0) < 5000:
            recommendations.append({
                'category': 'activity',
                'message': random.choice(self.recommendation_templates['activity']),
                'priority': 'high' if user_data.get('activity', {}).get('steps', 0) < 3000 else 'medium'
            })
        
        # Nutrition recommendations
        nutrition_score = self.multimodal_model._analyze_nutrition(user_data.get('nutrition', {}))
        if nutrition_score < 70:
            recommendations.append({
                'category': 'nutrition',
                'message': random.choice(self.recommendation_templates['nutrition']),
                'priority': 'medium'
            })
        
        # Sleep recommendations
        if user_data.get('sleep', {}).get('duration_hours', 0) < 7:
            recommendations.append({
                'category': 'sleep',
                'message': random.choice(self.recommendation_templates['sleep']),
                'priority': 'high'
            })
        
        # Stress recommendations
        if user_data.get('stress', {}).get('stress_level', 0) > 6:
            recommendations.append({
                'category': 'stress',
                'message': random.choice(self.recommendation_templates['stress']),
                'priority': 'high'
            })
        
        return recommendations[:4]  # Return top 4 recommendations
    
    def _create_daily_plan(self, goals, user_data):
        """Create personalized daily health plan"""
        plan = {
            'morning': [
                'Drink a glass of water upon waking',
                '5-10 minutes of light stretching',
                'Healthy breakfast with protein'
            ],
            'afternoon': [
                'Take a short walk after lunch',
                'Stay hydrated with water',
                '5-minute movement break'
            ],
            'evening': [
                'Digital detox 1 hour before bed',
                'Relaxing activity (reading, meditation)',
                'Prepare for 7-8 hours of sleep'
            ]
        }
        
        # Customize based on goals
        if 'weight_loss' in goals:
            plan['morning'].append('30-minute cardio workout')
            plan['afternoon'].append('Healthy protein-rich snack')
        
        if 'muscle_gain' in goals:
            plan['morning'].append('Strength training session')
            plan['afternoon'].append('Post-workout nutrition')
        
        if 'stress_reduction' in goals:
            plan['morning'].append('10-minute meditation')
            plan['evening'].insert(0, 'Evening relaxation practice')
        
        if 'better_sleep' in goals:
            plan['evening'].append('Consistent bedtime routine')
        
        return plan
    
    def _calculate_trends(self, user_data):
        """Calculate health trends from historical data"""
        if len(user_data) < 3:
            return {'status': 'Insufficient data for trend analysis'}
        
        return {
            'activity_trend': '📈 Improving' if len(user_data) > 5 else '📊 Establishing baseline',
            'sleep_consistency': '✅ Stable' if len(user_data) > 3 else '🔄 Building routine',
            'nutrition_quality': '🌱 Good' if len(user_data) > 2 else '🍎 Starting journey',
            'overall_progress': '🌟 Positive trajectory'
        }
    
    def _identify_achievements(self, user_data, profile):
        """Identify user achievements"""
        achievements = []
        
        if len(user_data) >= 3:
            achievements.append('3-day consistent tracking! 🎯')
        
        if len(user_data) >= 7:
            achievements.append('1-week health journey! 📅')
        
        # Check for activity consistency
        activity_days = sum(1 for entry in user_data if entry.get('type') == 'activity')
        if activity_days >= 5:
            achievements.append('Active lifestyle commitment! 💪')
        
        return achievements
    
    def _identify_improvement_areas(self, user_data, profile):
        """Identify areas for improvement"""
        areas = []
        
        if len(user_data) < 2:
            return ['Start tracking daily habits']
        
        recent_data = user_data[-1] if user_data else {}
        
        if recent_data.get('data', {}).get('duration_hours', 0) < 7:
            areas.append('Sleep duration optimization')
        
        if recent_data.get('data', {}).get('steps', 0) < 5000:
            areas.append('Daily activity increase')
        
        return areas
    
    def _get_default_recommendations(self, profile):
        """Get default recommendations for new users"""
        return {
            'health_insights': {
                'health_score': 50,
                'insights': ['Welcome! Start tracking your health data to get personalized insights.'],
                'timestamp': datetime.now().isoformat()
            },
            'recommendations': [{
                'category': 'general',
                'message': 'Begin by logging your daily activities, nutrition, and sleep patterns.',
                'priority': 'info'
            }]
        }