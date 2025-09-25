from datetime import datetime, timedelta
from collections import defaultdict

class UserStorage:
    def __init__(self):
        self.users = {}
        self.health_data = defaultdict(list)
    
    def save_user(self, user_id, user_data):
        """Save user profile data"""
        self.users[user_id] = user_data
    
    def get_user(self, user_id):
        """Get user profile data"""
        return self.users.get(user_id)
    
    def save_health_data(self, user_id, data_type, data):
        """Save health data with timestamp"""
        timestamped_data = {
            'type': data_type,
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
        self.health_data[user_id].append(timestamped_data)
    
    def get_recent_health_data(self, user_id, hours=24):
        """Get recent health data (last 24 hours by default)"""
        if user_id not in self.health_data:
            return {}
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_data = []
        
        for entry in self.health_data[user_id]:
            entry_time = datetime.fromisoformat(entry['timestamp'])
            if entry_time >= cutoff_time:
                recent_data.append(entry)
        
        # Organize by data type
        organized_data = {}
        for entry in recent_data:
            data_type = entry['type']
            if data_type not in organized_data:
                organized_data[data_type] = entry['data']
            else:
                # Merge data if multiple entries of same type
                if isinstance(organized_data[data_type], dict):
                    organized_data[data_type].update(entry['data'])
        
        return organized_data
    
    def get_health_history(self, user_id, days=7):
        """Get health data history for trend analysis"""
        if user_id not in self.health_data:
            return []
        
        cutoff_time = datetime.now() - timedelta(days=days)
        history = []
        
        for entry in self.health_data[user_id]:
            entry_time = datetime.fromisoformat(entry['timestamp'])
            if entry_time >= cutoff_time:
                history.append(entry)
        
        return history
    
    def delete_user_data(self, user_id):
        """Delete all user data (GDPR compliance)"""
        if user_id in self.users:
            del self.users[user_id]
        if user_id in self.health_data:
            del self.health_data[user_id]
        return True