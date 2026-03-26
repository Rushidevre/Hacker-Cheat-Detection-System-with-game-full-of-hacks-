"""
Real-time Anti-Cheat Detection System
Loads trained ML models and monitors player behavior for cheating
"""

import pickle
import numpy as np
import pandas as pd
import time
from typing import Dict, List, Tuple, Optional
from collections import deque
import warnings
warnings.filterwarnings('ignore')


class AntiCheatDetector:
    """
    Real-time anti-cheat detection using trained ML models
    Monitors player behavior and flags suspicious activities
    """
    
    def __init__(self, model_file: str = "anti_cheat_model.pkl", 
                 scaler_file: str = "feature_scaler.pkl"):
        self.model_file = model_file
        self.scaler_file = scaler_file
        
        # Detection models
        self.model = None
        self.scaler = None
        
        # Detection settings
        self.detection_threshold = 0.85  # Confidence threshold for cheat detection
        self.detection_interval = 2.0  # Check every 2 seconds
        self.min_data_points = 10  # Minimum data points before detection
        
        # Player tracking
        self.player_data = {}
        self.last_detection_time = {}
        self.detection_history = deque(maxlen=50)  # Track last 50 detections
        
        # Load models
        self._load_models()
        
        print(f"[ANTI_CHEAT] Real-time detection system initialized")
        print(f"[ANTI_CHEAT] Detection threshold: {self.detection_threshold}")
        print(f"[ANTI_CHEAT] Detection interval: {self.detection_interval}s")
    
    def _load_models(self):
        """Load trained ML models and scaler"""
        try:
            # Load Random Forest model
            with open(self.model_file, 'rb') as f:
                self.model = pickle.load(f)
            print(f"[ANTI_CHEAT] Model loaded: {self.model_file}")
            
            # Load feature scaler
            with open(self.scaler_file, 'rb') as f:
                self.scaler = pickle.load(f)
            print(f"[ANTI_CHEAT] Scaler loaded: {self.scaler_file}")
            
            return True
            
        except FileNotFoundError as e:
            print(f"[ANTI_CHEAT] ERROR: Model files not found!")
            print(f"[ANTI_CHEAT] Please run train_model.py first to train models.")
            print(f"[ANTI_CHEAT] Missing: {e}")
            return False
        except Exception as e:
            print(f"[ANTI_CHEAT] ERROR loading models: {e}")
            return False
    
    def add_player(self, player_id: int):
        """Add a player to monitor"""
        self.player_data[player_id] = {
            'positions': deque(maxlen=20),
            'velocities': deque(maxlen=20),
            'reaction_times': deque(maxlen=10),
            'shot_times': deque(maxlen=10),
            'distances': deque(maxlen=20),
            'enemy_visible': deque(maxlen=20),
            'last_check_time': 0
        }
        self.last_detection_time[player_id] = 0
        print(f"[ANTI_CHEAT] Added Player {player_id} to monitoring")
    
    def update_player_position(self, player_id: int, x: float, y: float, 
                           enemy_pos: Optional[Tuple[float, float]] = None):
        """Update player position and calculate metrics"""
        if player_id not in self.player_data:
            self.add_player(player_id)
        
        data = self.player_data[player_id]
        current_time = time.time()
        
        # Store position
        data['positions'].append((x, y))
        
        # Calculate velocity
        if len(data['positions']) >= 2:
            prev_pos = data['positions'][-2]
            dt = current_time - data['last_check_time'] if data['last_check_time'] > 0 else 0.016
            if dt > 0:
                vx = (x - prev_pos[0]) / dt
                vy = (y - prev_pos[1]) / dt
                velocity = np.sqrt(vx**2 + vy**2)
                data['velocities'].append(velocity)
        
        # Calculate distance to enemy
        if enemy_pos:
            distance = np.sqrt((x - enemy_pos[0])**2 + (y - enemy_pos[1])**2)
            data['distances'].append(distance)
            
            # Check enemy visibility (simplified)
            visible = 1 if 0 < distance < 500 else 0
            data['enemy_visible'].append(visible)
        
        data['last_check_time'] = current_time
    
    def log_shot(self, player_id: int, hit: bool, enemy_pos: Optional[Tuple[float, float]] = None):
        """Log a shot for analysis"""
        if player_id not in self.player_data:
            self.add_player(player_id)
        
        data = self.player_data[player_id]
        current_time = time.time()
        
        # Record shot time
        data['shot_times'].append(current_time)
        
        # Calculate reaction time (simplified)
        if enemy_pos and len(data['positions']) > 0:
            last_pos = data['positions'][-1]
            distance = np.sqrt((last_pos[0] - enemy_pos[0])**2 + (last_pos[1] - enemy_pos[1])**2)
            reaction_time = 0.1 if distance > 100 else 0.05  # Simplified reaction time
            data['reaction_times'].append(reaction_time)
    
    def check_player(self, player_id: int) -> Dict:
        """Check player for cheating behavior"""
        if player_id not in self.player_data:
            return {'detected': False, 'confidence': 0.0}
        
        current_time = time.time()
        last_check = self.last_detection_time.get(player_id, 0)
        
        # Only check at specified interval
        if current_time - last_check < self.detection_interval:
            return {'detected': False, 'confidence': 0.0}
        
        data = self.player_data[player_id]
        
        # Need minimum data points
        if len(data['positions']) < self.min_data_points:
            return {'detected': False, 'confidence': 0.0, 'reason': 'Insufficient data'}
        
        # Extract features
        features = self._extract_features(player_id)
        if features is None:
            return {'detected': False, 'confidence': 0.0, 'reason': 'Feature extraction failed'}
        
        # Make prediction
        try:
            # Scale features
            features_scaled = self.scaler.transform([features])
            
            # Get prediction probability
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(features_scaled)[0]
                cheat_probability = probabilities[1]  # Probability of class 1 (cheat)
            else:
                # For models without predict_proba
                prediction = self.model.predict(features_scaled)[0]
                cheat_probability = 1.0 if prediction == 1 else 0.0
            
            # Update last check time
            self.last_detection_time[player_id] = current_time
            
            # Determine detection
            detected = cheat_probability >= self.detection_threshold
            
            result = {
                'detected': detected,
                'confidence': cheat_probability,
                'features': features,
                'player_id': player_id
            }
            
            # Log detection
            if detected:
                self._log_suspicious_behavior(player_id, cheat_probability, features)
            
            return result
            
        except Exception as e:
            print(f"[ANTI_CHEAT] Error during detection: {e}")
            return {'detected': False, 'confidence': 0.0, 'reason': f'Detection error: {e}'}
    
    def _extract_features(self, player_id: int) -> Optional[List[float]]:
        """Extract ML features from player data"""
        try:
            data = self.player_data[player_id]
            
            # Basic statistics
            avg_velocity = np.mean(data['velocities']) if data['velocities'] else 0
            max_velocity = np.max(data['velocities']) if data['velocities'] else 0
            avg_distance = np.mean(data['distances']) if data['distances'] else 0
            avg_reaction = np.mean(data['reaction_times']) if data['reaction_times'] else 0.1
            
            # Shot timing
            shot_times = list(data['shot_times'])
            time_between_shots = []
            if len(shot_times) >= 2:
                for i in range(1, len(shot_times)):
                    time_between_shots.append(shot_times[i] - shot_times[i-1])
            avg_time_between_shots = np.mean(time_between_shots) if time_between_shots else 0.5
            
            # Enemy visibility ratio
            visible_ratio = np.mean(data['enemy_visible']) if data['enemy_visible'] else 0
            
            # Advanced features
            velocity_std = np.std(data['velocities']) if len(data['velocities']) > 1 else 0
            distance_std = np.std(data['distances']) if len(data['distances']) > 1 else 0
            
            # Feature engineering
            velocity_reaction_ratio = avg_velocity / (avg_reaction + 0.001)
            speed_distance_ratio = avg_velocity / (avg_distance + 1)
            
            features = [
                avg_velocity,
                avg_distance,
                avg_reaction,
                avg_time_between_shots,
                visible_ratio,
                velocity_reaction_ratio,
                speed_distance_ratio,
                velocity_std,
                distance_std
            ]
            
            return features
            
        except Exception as e:
            print(f"[ANTI_CHEAT] Feature extraction error: {e}")
            return None
    
    def _log_suspicious_behavior(self, player_id: int, confidence: float, features: List[float]):
        """Log suspicious behavior detection"""
        detection_data = {
            'timestamp': time.time(),
            'player_id': player_id,
            'confidence': confidence,
            'features': features,
            'alert_level': 'HIGH' if confidence > 0.95 else 'MEDIUM'
        }
        
        self.detection_history.append(detection_data)
        
        # Console warning
        alert_level = "🚨 HIGH" if confidence > 0.95 else "⚠️ MEDIUM"
        print(f"\n{alert_level} CONFIDENCE CHEAT DETECTED!")
        print(f"[ANTI_CHEAT] Player {player_id} - Confidence: {confidence:.3f}")
        print(f"[ANTI_CHEAT] Features: Velocity={features[0]:.2f}, Distance={features[1]:.2f}")
        print(f"[ANTI_CHEAT] Reaction={features[2]:.3f}s, ShotInterval={features[3]:.3f}s")
        print(f"[ANTI_CHEAT] Visibility={features[4]:.2f}, Alert: {alert_level}")
        print("-" * 50)
    
    def get_detection_statistics(self) -> Dict:
        """Get detection statistics"""
        if not self.detection_history:
            return {'total_detections': 0, 'high_confidence': 0, 'medium_confidence': 0}
        
        total = len(self.detection_history)
        high_conf = sum(1 for d in self.detection_history if d['confidence'] > 0.95)
        medium_conf = total - high_conf
        
        return {
            'total_detections': total,
            'high_confidence': high_conf,
            'medium_confidence': medium_conf,
            'detection_rate': total / len(self.player_data) if self.player_data else 0
        }
    
    def set_detection_threshold(self, threshold: float):
        """Update detection threshold"""
        if 0.0 <= threshold <= 1.0:
            self.detection_threshold = threshold
            print(f"[ANTI_CHEAT] Detection threshold updated to {threshold}")
        else:
            print(f"[ANTI_CHEAT] Invalid threshold: {threshold}. Must be between 0.0 and 1.0")
    
    def reset_player_data(self, player_id: int):
        """Reset data for specific player"""
        if player_id in self.player_data:
            self.player_data[player_id] = {
                'positions': deque(maxlen=20),
                'velocities': deque(maxlen=20),
                'reaction_times': deque(maxlen=10),
                'shot_times': deque(maxlen=10),
                'distances': deque(maxlen=20),
                'enemy_visible': deque(maxlen=20),
                'last_check_time': 0
            }
            print(f"[ANTI_CHEAT] Reset data for Player {player_id}")


# Integration helper for game
class GameAntiCheatSystem:
    """
    Helper class to integrate anti-cheat detection with the main game
    Provides clean interface for real-time monitoring
    """
    
    def __init__(self):
        self.detector = AntiCheatDetector()
        self.last_update_time = 0
        self.update_interval = 0.1  # Update every 100ms
        
        # Check if models loaded successfully
        self.models_loaded = hasattr(self.detector, 'model') and self.detector.model is not None
    
    def is_ready(self) -> bool:
        """Check if anti-cheat system is ready"""
        return self.models_loaded
    
    def update_player(self, player_id: int, x: float, y: float, 
                    enemy_pos: Optional[Tuple[float, float]] = None):
        """Update player data for monitoring"""
        if not self.is_ready():
            return
        
        current_time = time.time()
        
        # Update at specified interval
        if current_time - self.last_update_time >= self.update_interval:
            self.detector.update_player_position(player_id, x, y, enemy_pos)
            self.last_update_time = current_time
    
    def log_shot(self, player_id: int, hit: bool, enemy_pos: Optional[Tuple[float, float]] = None):
        """Log shot for anti-cheat analysis"""
        if not self.is_ready():
            return
        
        self.detector.log_shot(player_id, hit, enemy_pos)
    
    def check_player(self, player_id: int) -> Dict:
        """Check if player is cheating"""
        if not self.is_ready():
            return {'detected': False, 'confidence': 0.0, 'reason': 'Models not loaded'}
        
        return self.detector.check_player(player_id)
    
    def get_statistics(self) -> Dict:
        """Get anti-cheat statistics"""
        return self.detector.get_detection_statistics()
    
    def set_threshold(self, threshold: float):
        """Set detection threshold"""
        self.detector.set_detection_threshold(threshold)


# Demo function
def demo_detection():
    """Demonstrate the anti-cheat detection system"""
    print("=" * 60)
    print("ANTI-CHEAT DETECTION SYSTEM DEMO")
    print("=" * 60)
    
    system = GameAntiCheatSystem()
    
    if not system.is_ready():
        print("Models not loaded. Please run train_model.py first.")
        return
    
    # Simulate player data
    print("Simulating player behavior...")
    
    # Normal behavior
    for i in range(50):
        system.update_player(1, 100 + i*2, 100 + i, (200, 200))
        if i % 10 == 0:
            system.log_shot(1, True, (200, 200))
    
    # Check for cheats
    result = system.check_player(1)
    print(f"Detection result: {result}")
    
    # Get statistics
    stats = system.get_statistics()
    print(f"Statistics: {stats}")


if __name__ == "__main__":
    demo_detection()
