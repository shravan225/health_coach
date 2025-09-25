from datetime import datetime, time

class RecommendationEngine:
    def __init__(self):
        self.context_rules = {
            'morning': {
                'activity': 'Consider morning exercise to boost energy',
                'nutrition': 'Start with a protein-rich breakfast',
                'sleep': 'Maintain consistent wake-up time'
            },
            'afternoon': {
                'activity': 'Take a walk after lunch for digestion',
                'nutrition': 'Stay hydrated with water instead of sugary drinks',
                'stress': 'Practice deep breathing during breaks'
            },
            'evening': {
                'activity': 'Light stretching before bed',
                'nutrition': 'Avoid heavy meals 2 hours before sleep',
                'sleep': 'Create a relaxing bedtime routine'
            }
        }
    
    def generate_context_aware_recommendations(self, user_data, current_time=None):
        """Generate recommendations based on time of day and user context"""
        if current_time is None:
            current_time = datetime.now().time()
        
        # Determine time of day context
        if current_time < time(12, 0):
            time_context = 'morning'
        elif current_time < time(17, 0):
            time_context = 'afternoon'
        else:
            time_context = 'evening'
        
        recommendations = []
        
        # Add time-based recommendations
        time_recommendations = self.context_rules[time_context]
        for category, message in time_recommendations.items():
            recommendations.append({
                'category': category,
                'message': message,
                'context': time_context,
                'priority': 'medium'
            })
        
        # Add data-driven recommendations
        data_driven_recs = self._generate_data_driven_recommendations(user_data)
        recommendations.extend(data_driven_recs)
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def _generate_data_driven_recommendations(self, user_data):
        """Generate recommendations based on user data patterns"""
        recommendations = []
        
        # Analyze recent activity patterns
        if 'activity' in user_data:
            recent_activity = user_data['activity']
            if recent_activity.get('steps', 0) < 3000:
                recommendations.append({
                    'category': 'activity',
                    'message': 'Low activity detected. Try a 10-minute walk to get moving!',
                    'priority': 'high'
                })
        
        # Analyze sleep patterns
        if 'sleep' in user_data:
            sleep_data = user_data['sleep']
            if sleep_data.get('duration_hours', 0) < 6:
                recommendations.append({
                    'category': 'sleep',
                    'message': 'Insufficient sleep detected. Consider an earlier bedtime tonight.',
                    'priority': 'high'
                })
        
        # Analyze nutrition patterns
        if 'nutrition' in user_data:
            nutrition_data = user_data['nutrition']
            if nutrition_data.get('calories', 0) > 3000:
                recommendations.append({
                    'category': 'nutrition',
                    'message': 'High calorie intake. Consider lighter meal options.',
                    'priority': 'medium'
                })
        
        return recommendations