import numpy as np
import librosa
import io

class AudioProcessor:
    def __init__(self):
        self.sample_rate = 22050
    
    def analyze_mood(self, audio_file):
        """Analyze audio for mood and stress indicators"""
        try:
            # Load audio file
            audio_data, sr = librosa.load(io.BytesIO(audio_file.read()), 
                                         sr=self.sample_rate)
            
            # Extract audio features
            features = self._extract_audio_features(audio_data, sr)
            
            # Analyze mood based on features
            mood_analysis = self._analyze_mood_from_features(features)
            
            return mood_analysis
            
        except Exception as e:
            return {
                'error': str(e),
                'mood_score': 5,
                'stress_level': 5,
                'energy_level': 5,
                'confidence': 0.0
            }
    
    def _extract_audio_features(self, audio_data, sr):
        """Extract relevant audio features for mood analysis"""
        features = {}
        
        # Fundamental frequency (pitch)
        f0 = librosa.piptrack(y=audio_data, sr=sr)
        f0_values = f0[0][f0[0] > 0]  # Remove zeros
        if len(f0_values) > 0:
            features['pitch_mean'] = np.mean(f0_values)
            features['pitch_std'] = np.std(f0_values)
        else:
            features['pitch_mean'] = 100
            features['pitch_std'] = 10
        
        # Energy/volume
        features['energy'] = np.mean(audio_data ** 2)
        
        # Spectral features
        spectral_centroid = librosa.feature.spectral_centroid(y=audio_data, sr=sr)
        features['spectral_centroid'] = np.mean(spectral_centroid)
        
        mfccs = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
        features['mfcc_mean'] = np.mean(mfccs, axis=1)
        
        # Speech rate (simplified)
        onset_frames = librosa.onset.onset_detect(y=audio_data, sr=sr)
        features['speech_rate'] = len(onset_frames) / (len(audio_data) / sr)
        
        return features
    
    def _analyze_mood_from_features(self, features):
        """Analyze mood based on audio features"""
        mood_score = 5  # Neutral baseline
        stress_level = 5
        energy_level = 5
        
        # Simplified mood analysis based on audio features
        pitch_variation = features['pitch_std'] / features['pitch_mean']
        
        # High pitch variation often indicates emotional speech
        if pitch_variation > 0.3:
            mood_score += 2  # More expressive/emotional
        else:
            mood_score -= 1  # More monotonic/neutral
        
        # Energy level correlates with vocal energy
        if features['energy'] > 0.01:
            energy_level += 2
        else:
            energy_level -= 2
        
        # High spectral centroid often indicates stress/tension
        if features['spectral_centroid'] > 2000:
            stress_level += 2
        
        # Fast speech rate can indicate stress or excitement
        if features['speech_rate'] > 5:
            stress_level += 1
            energy_level += 1
        
        return {
            'mood_score': max(1, min(10, mood_score)),
            'stress_level': max(1, min(10, stress_level)),
            'energy_level': max(1, min(10, energy_level)),
            'analysis_confidence': 0.7,  # Simulated confidence
            'features_used': list(features.keys()),
            'timestamp': np.datetime64('now').astype(str)
        }