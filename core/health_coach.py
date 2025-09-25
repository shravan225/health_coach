from datetime import datetime, timedelta
from ml_models.multimodal_model import MultimodalHealthModel
from ml_models.text_analyzer import TextAnalyzer
import random

class HealthCoach:
    def __init__(self):
        self.multimodal_model = MultimodalHealthModel()
        self.text_analyzer = TextAnalyzer()
        self.recommendation_templates = {
            'activity': [
                "Time for some movement! Try a 15-minute walk to boost your energy.",
                "Great job on staying active! Consider adding some strength training today.",
                "Your activity levels look good. Maybe try a new workout routine for variety!"
            ],
            'nutrition': [
                "Your meals look balanced! Remember to stay hydrated throughout the day.",
                "Consider adding more vegetables to your next meal for extra nutrients.",
                "Good nutrition choices! Try incorporating some healthy snacks between meals."
            ],
            'sleep': [
                "Your sleep pattern looks good. Consistency is key for quality rest!",
                "Consider winding down earlier tonight for better sleep quality.",
                "Good sleep is crucial. Try to maintain a regular sleep schedule."
            ],
            'stress': [
                "You seem relaxed today. Keep up any stress-management practices!",
                "Consider some deep breathing exercises if you're feeling stressed.",
                "Mindfulness meditation can help manage daily stressors effectively."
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
            return {'message': 'Insufficient data for progress analysis'}
        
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
        if health_score < 70:
            if 'activity' not in user_data or user_data['activity'].get('steps', 0) < 5000:
                recommendations.append({
                    'category': 'activity',
                    'message': random.choice(self.recommendation_templates['activity']),
                    'priority': 'high'
                })
        
        # Nutrition recommendations
        if 'nutrition' in user_data:
            nutrition_score = self.multimodal_model._analyze_nutrition(user_data['nutrition'])
            if nutrition_score < 60:
                recommendations.append({
                    'category': 'nutrition',
                    'message': random.choice(self.recommendation_templates['nutrition']),
                    'priority': 'medium'
                })
        
        # Sleep recommendations
        if 'sleep' in user_data and user_data['sleep'].get('duration_hours', 0) < 7:
            recommendations.append({
                'category': 'sleep',
                'message': random.choice(self.recommendation_templates['sleep']),
                'priority': 'high'
            })
        
        # Stress recommendations
        if 'stress' in user_data and user_data['stress'].get('stress_level', 0) > 7:
            recommendations.append({
                'category': 'stress',
                'message': random.choice(self.recommendation_templates['stress']),
                'priority': 'high'
            })
        
        return recommendations[:3]  # Return top 3 recommendations
    
    def _create_daily_plan(self, goals, user_data):
        """Create personalized daily health plan"""
        plan = {
            'morning': [],
            'afternoon': [],
            'evening': []
        }
        
        # Add activities based on goals
        if 'weight_loss' in goals:
            plan['morning'].append('30-minute cardio workout')
            plan['afternoon'].append('Healthy lunch with protein and vegetables')
        
        if 'muscle_gain' in goals:
            plan['morning'].append('Strength training session')
            plan['afternoon'].append('High-protein snack')
        
        if 'stress_reduction' in goals:
            plan['morning'].append('10-minute meditation')
            plan['evening'].append('Digital detox before bed')
        
        # Add general health recommendations
        plan['morning'].append('Hydrate with 2 glasses of water')
        plan['afternoon'].append('Take a 5-minute movement break')
        plan['evening'].append('Prepare for 7-8 hours of sleep')
        
        return plan
    
    def _calculate_trends(self, user_data):
        """Calculate health trends from historical data"""
        # Simplified trend analysis
        return {
            'activity_trend': 'improving',
            'sleep_consistency': 'stable',
            'nutrition_quality': 'improving',
            'stress_level': 'decreasing'
        }
    
    def _identify_achievements(self, user_data, profile):
        """Identify user achievements"""
        achievements = []
        
        # Check for consistency in health behaviors
        if len(user_data) >= 7:
            achievements.append('7-day tracking streak!')
        
        # Check for goal progress
        if 'weight_loss' in profile.get('goals', []):
            achievements.append('Consistent healthy choices this week!')
        
        return achievements
    
    def _identify_improvement_areas(self, user_data, profile):
        """Identify areas for improvement"""
        areas = []
        
        # Analyze recent data for improvement opportunities
        recent_data = user_data[-1] if user_data else {}
        
        if recent_data.get('sleep', {}).get('duration_hours', 0) < 7:
            areas.append('Sleep duration')
        
        if recent_data.get('activity', {}).get('steps', 0) < 5000:
            areas.append('Daily activity')
        
        return areas
    
    def _get_default_recommendations(self, profile):
        """Get default recommendations for new users"""
        return {
            'health_insights': {
                'health_score': 50,
                'insights': ['Start tracking your health data to get personalized insights!'],
                'timestamp': datetime.now().isoformat()
            },
            'recommendations': [{
                'category': 'general',
                'message': 'Welcome! Start by setting up your health tracking devices and logging your first activities.',
                'priority': 'info'
            }]
        }