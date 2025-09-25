import re
from datetime import datetime

class TextAnalyzer:
    def __init__(self):
        self.positive_words = set([
            'good', 'great', 'excellent', 'happy', 'energetic', 'healthy',
            'strong', 'motivated', 'progress', 'improve', 'better', 'well'
        ])
        
        self.negative_words = set([
            'tired', 'sick', 'pain', 'stress', 'anxious', 'depressed',
            'weak', 'unmotivated', 'bad', 'poor', 'worse', 'struggle'
        ])
        
        self.health_keywords = {
            'exercise': ['run', 'walk', 'gym', 'workout', 'exercise', 'yoga'],
            'nutrition': ['eat', 'food', 'meal', 'diet', 'nutrition', 'calories'],
            'sleep': ['sleep', 'rest', 'tired', 'energy', 'fatigue'],
            'stress': ['stress', 'anxious', 'relax', 'meditate', 'calm']
        }
    
    def analyze_journal_entry(self, text):
        """Analyze text journal entry for mood and health insights"""
        if not text:
            return {'mood_score': 5, 'topics': [], 'sentiment': 'neutral'}
        
        text_lower = text.lower()
        
        # Sentiment analysis
        positive_count = sum(1 for word in self.positive_words if word in text_lower)
        negative_count = sum(1 for word in self.negative_words if word in text_lower)
        
        mood_score = 5  # Neutral baseline
        if positive_count > negative_count:
            mood_score += min(3, (positive_count - negative_count) * 0.5)
            sentiment = 'positive'
        elif negative_count > positive_count:
            mood_score -= min(3, (negative_count - positive_count) * 0.5)
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        # Topic detection
        topics = []
        for topic, keywords in self.health_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)
        
        # Stress level estimation
        stress_keywords = ['stress', 'pressure', 'overwhelm', 'anxious', 'worry']
        stress_level = sum(1 for word in stress_keywords if word in text_lower)
        stress_level = min(10, stress_level * 2)  # Scale to 1-10
        
        return {
            'mood_score': max(1, min(10, mood_score)),
            'sentiment': sentiment,
            'topics': topics,
            'stress_level': stress_level,
            'word_count': len(text.split()),
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def extract_health_metrics(self, text):
        """Extract numerical health metrics from text"""
        patterns = {
            'weight': r'(\d+)\s*(kg|kgs|pounds?|lbs)',
            'steps': r'(\d+)\s*steps',
            'sleep': r'(\d+\.?\d*)\s*hours? sleep',
            'calories': r'(\d+)\s*calories'
        }
        
        metrics = {}
        for metric, pattern in patterns.items():
            matches = re.findall(pattern, text.lower())
            if matches:
                metrics[metric] = float(matches[0][0])
        
        return metrics