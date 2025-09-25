import numpy as np
from datetime import datetime, timedelta

class MultimodalHealthModel:
    def __init__(self):
        self.weights = {
            'activity': 0.3,
            'nutrition': 0.25,
            'sleep': 0.25,
            'stress': 0.2
        }
    
    def fuse_data(self, user_data):
        """Fuse multimodal data into comprehensive health insights"""
        health_score = 0
        insights = []
        
        # Activity analysis
        if 'activity' in user_data:
            activity_score = self._analyze_activity(user_data['activity'])
            health_score += activity_score * self.weights['activity']
            insights.extend(self._get_activity_insights(user_data['activity']))
        
        # Nutrition analysis
        if 'nutrition' in user_data:
            nutrition_score = self._analyze_nutrition(user_data['nutrition'])
            health_score += nutrition_score * self.weights['nutrition']
            insights.extend(self._get_nutrition_insights(user_data['nutrition']))
        
        # Sleep analysis
        if 'sleep' in user_data:
            sleep_score = self._analyze_sleep(user_data['sleep'])
            health_score += sleep_score * self.weights['sleep']
            insights.extend(self._get_sleep_insights(user_data['sleep']))
        
        # Stress analysis
        if 'stress' in user_data:
            stress_score = self._analyze_stress(user_data['stress'])
            health_score += stress_score * self.weights['stress']
            insights.extend(self._get_stress_insights(user_data['stress']))
        
        return {
            'health_score': min(100, max(0, health_score)),
            'insights': insights,
            'timestamp': datetime.now().isoformat()
        }
    
    def _analyze_activity(self, activity_data):
        """Analyze physical activity data"""
        if not activity_data:
            return 50
        
        score = 50
        # Simulate activity analysis based on steps, exercise duration, etc.
        if 'steps' in activity_data:
            steps = activity_data['steps']
            if steps >= 10000:
                score += 25
            elif steps >= 5000:
                score += 10
            else:
                score -= 15
        
        if 'exercise_minutes' in activity_data:
            exercise = activity_data['exercise_minutes']
            if exercise >= 30:
                score += 20
            elif exercise >= 15:
                score += 10
        
        return min(100, max(0, score))
    
    def _analyze_nutrition(self, nutrition_data):
        """Analyze nutrition data"""
        if not nutrition_data:
            return 50
        
        score = 50
        # Simulate nutrition analysis
        if 'calories' in nutrition_data:
            calories = nutrition_data['calories']
            # Simple calorie balance check
            if 1500 <= calories <= 2500:  # Adjust based on user profile
                score += 20
            elif calories < 1000 or calories > 3500:
                score -= 20
        
        if 'food_items' in nutrition_data:
            healthy_items = sum(1 for item in nutrition_data['food_items'] 
                              if self._is_healthy_food(item))
            total_items = len(nutrition_data['food_items'])
            if total_items > 0:
                healthy_ratio = healthy_items / total_items
                score += (healthy_ratio - 0.5) * 40
        
        return min(100, max(0, score))
    
    def _analyze_sleep(self, sleep_data):
        """Analyze sleep data"""
        if not sleep_data:
            return 50
        
        score = 50
        if 'duration_hours' in sleep_data:
            duration = sleep_data['duration_hours']
            if 7 <= duration <= 9:
                score += 25
            elif duration < 6:
                score -= 20
            else:
                score -= 10
        
        if 'quality' in sleep_data:
            quality = sleep_data['quality']
            score += (quality - 5) * 5  # Assuming 1-10 scale
        
        return min(100, max(0, score))
    
    def _analyze_stress(self, stress_data):
        """Analyze stress data"""
        if not stress_data:
            return 50
        
        score = 50
        if 'mood_score' in stress_data:
            mood = stress_data['mood_score']  # 1-10 scale, 10 being best
            score += (mood - 5) * 6
        
        if 'stress_level' in stress_data:
            stress = stress_data['stress_level']  # 1-10 scale, 10 being worst
            score -= (stress - 5) * 6
        
        return min(100, max(0, score))
    
    def _is_healthy_food(self, food_item):
        """Simple healthy food classifier"""
        healthy_keywords = ['vegetable', 'fruit', 'salad', 'lean', 'whole grain', 
                           'nuts', 'seeds', 'legumes', 'fish', 'chicken breast']
        unhealthy_keywords = ['fried', 'sugar', 'candy', 'soda', 'fast food', 
                             'processed', 'pastry', 'ice cream']
        
        food_lower = food_item.lower()
        if any(keyword in food_lower for keyword in unhealthy_keywords):
            return False
        if any(keyword in food_lower for keyword in healthy_keywords):
            return True
        return True  # Neutral default
    
    def _get_activity_insights(self, activity_data):
        insights = []
        if activity_data.get('steps', 0) < 5000:
            insights.append("Consider increasing your daily steps for better cardiovascular health")
        if activity_data.get('exercise_minutes', 0) < 30:
            insights.append("Try to incorporate at least 30 minutes of moderate exercise daily")
        return insights
    
    def _get_nutrition_insights(self, nutrition_data):
        insights = []
        if nutrition_data.get('calories', 0) > 3000:
            insights.append("Consider moderating calorie intake for balanced nutrition")
        return insights
    
    def _get_sleep_insights(self, sleep_data):
        insights = []
        if sleep_data.get('duration_hours', 0) < 7:
            insights.append("Aim for 7-9 hours of sleep for optimal recovery and health")
        return insights
    
    def _get_stress_insights(self, stress_data):
        insights = []
        if stress_data.get('stress_level', 0) > 7:
            insights.append("High stress detected. Consider relaxation techniques or breaks")
        return insights