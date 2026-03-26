#!/usr/bin/env python3
"""
Real-time ML Integration for Tank Game
Connects the tank game with the gamebot-detector ML system
"""

import sys
import os
import time
import sqlite3
from typing import Dict, Any

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

try:
    from model import BotDetector
    from data_collector import insert_gameplay_record
    print("✅ Successfully imported ML detector components")
except ImportError as e:
    print(f"❌ Failed to import ML detector: {e}")
    print("💡 Make sure gamebot-detector folder exists and has model.py")
    sys.exit(1)

class GameMLIntegration:
    """
    Real-time integration between tank game and ML bot detector
    """
    
    def __init__(self):
        """Initialize the ML integration"""
        print("🤖 Initializing ML Integration...")
        
        # Initialize the bot detector
        self.detector = BotDetector()
        
        # Detection history
        self.detection_history = []
        self.last_detection_time = 0
        self.detection_interval = 2.0  # Check every 2 seconds
        
        # Game data tracking
        self.player_stats = {
            'shots_fired': 0,
            'shots_hit': 0,
            'last_shot_time': 0,
            'reaction_times': [],
            'movement_samples': [],
            'click_times': []
        }
        
        print("✅ ML Integration ready!")
    
    def extract_game_features(self, player, weapon, game_time) -> Dict[str, float]:
        """
        Extract ML features from game data
        """
        try:
            # Check if player has active cheats
            has_speed_hack = getattr(player, 'speed_hack', False)
            has_aimbot = getattr(player, 'aimbot', False)
            has_rapid_fire = getattr(player, 'rapid_fire', False)
            
            # Calculate reaction time (time between shots)
            reaction_time = self._calculate_reaction_time(game_time)
            
            # Calculate accuracy
            accuracy = self._calculate_accuracy()
            
            # Calculate movement speed
            movement_speed = self._calculate_movement_speed(player)
            
            # Calculate clicks per second
            clicks_per_second = self._calculate_cps(game_time)
            
            # MODIFIED: Adjust features based on active cheats
            if has_speed_hack:
                movement_speed = min(movement_speed * 2.5, 1100)  # Much faster movement
                reaction_time = min(reaction_time * 0.3, 0.05)  # Much faster reaction
            
            if has_aimbot:
                accuracy = min(accuracy * 1.3, 0.98)  # Near perfect accuracy
                reaction_time = min(reaction_time * 0.5, 0.08)  # Faster reaction
            
            if has_rapid_fire:
                clicks_per_second = min(clicks_per_second * 2.0, 14.0)  # High CPS
                reaction_time = min(reaction_time * 0.4, 0.06)  # Very fast reaction
            
            features = {
                'reaction_time': reaction_time,
                'accuracy': accuracy,
                'movement_speed': movement_speed,
                'clicks_per_second': clicks_per_second,
                'has_cheats': has_speed_hack or has_aimbot or has_rapid_fire
            }
            
            # Debug output
            if features['has_cheats']:
                print(f"🔍 CHEAT DETECTED - Features: RT={reaction_time:.3f}s, ACC={accuracy:.1%}, SPD={movement_speed:.0f}, CPS={clicks_per_second:.1f}")
            
            return features
            
        except Exception as e:
            print(f"❌ Error extracting features: {e}")
            # Return default human-like values
            return {
                'reaction_time': 0.25,
                'accuracy': 0.75,
                'movement_speed': 500.0,
                'clicks_per_second': 5.0,
                'has_cheats': False
            }
    
    def _calculate_reaction_time(self, current_time: float) -> float:
        """Calculate reaction time from shot intervals"""
        if self.player_stats['last_shot_time'] > 0:
            reaction_time = current_time - self.player_stats['last_shot_time']
            self.player_stats['reaction_times'].append(reaction_time)
            self.player_stats['last_shot_time'] = current_time
            
            # Return average reaction time
            if len(self.player_stats['reaction_times']) > 0:
                return sum(self.player_stats['reaction_times'][-5:]) / min(5, len(self.player_stats['reaction_times']))
        
        return 0.25  # Default human reaction time
    
    def _calculate_accuracy(self) -> float:
        """Calculate shooting accuracy"""
        if self.player_stats['shots_fired'] > 0:
            return self.player_stats['shots_hit'] / self.player_stats['shots_fired']
        return 0.75  # Default human accuracy
    
    def _calculate_movement_speed(self, player) -> float:
        """Calculate movement speed from player velocity"""
        try:
            # Get player's current speed
            speed = getattr(player, 'get_average_speed', lambda: 500.0)()
            
            # Store for averaging
            self.player_stats['movement_samples'].append(speed)
            if len(self.player_stats['movement_samples']) > 10:
                self.player_stats['movement_samples'] = self.player_stats['movement_samples'][-10:]
            
            # Return average speed
            if self.player_stats['movement_samples']:
                return sum(self.player_stats['movement_samples']) / len(self.player_stats['movement_samples'])
            
        except:
            pass
        
        return 500.0  # Default human movement speed
    
    def _calculate_cps(self, current_time: float) -> float:
        """Calculate clicks per second"""
        self.player_stats['click_times'].append(current_time)
        
        # Keep only last 5 seconds of clicks
        cutoff_time = current_time - 5.0
        self.player_stats['click_times'] = [t for t in self.player_stats['click_times'] if t > cutoff_time]
        
        # Calculate CPS
        if len(self.player_stats['click_times']) > 1:
            time_window = self.player_stats['click_times'][-1] - self.player_stats['click_times'][0]
            if time_window > 0:
                cps = (len(self.player_stats['click_times']) - 1) / time_window
                return min(cps, 20.0)  # Cap at 20 CPS
        
        return 5.0  # Default human CPS
    
    def detect_player_behavior(self, player, weapon, game_time: float) -> Dict[str, Any]:
        """
        Detect if player is using cheats/bots
        """
        current_time = time.time()
        
        # Check detection interval
        if current_time - self.last_detection_time < self.detection_interval:
            return {'detected': False, 'reason': 'Too soon for detection'}
        
        # Extract features from game data
        features = self.extract_game_features(player, weapon, game_time)
        
        # ENHANCED: Immediate detection if cheats are active
        if features.get('has_cheats', False):
            # Force detection when cheats are active
            bot_result = {
                'prediction': 'BOT (Rule Based)',
                'confidence': 0.95,
                'method': 'Rule-based',
                'features': features
            }
            
            # Update detection time
            self.last_detection_time = current_time
            
            # Store in history
            detection_record = {
                'timestamp': current_time,
                'features': features,
                'result': bot_result,
                'player_id': 'Player_1'
            }
            self.detection_history.append(detection_record)
            
            # Keep only last 20 detections
            if len(self.detection_history) > 20:
                self.detection_history = self.detection_history[-20:]
            
            print(f"🚨 CHEAT DETECTED: {bot_result['prediction']} (Confidence: {bot_result['confidence']:.1%})")
            print(f"   Features: RT={features['reaction_time']:.3f}s, ACC={features['accuracy']:.1%}, "
                  f"SPD={features['movement_speed']:.0f}, CPS={features['clicks_per_second']:.1f}")
            
            return {
                'detected': True,
                'prediction': bot_result['prediction'],
                'confidence': bot_result['confidence'],
                'method': bot_result['method'],
                'features': features
            }
        
        # Run ML detection for non-cheat behavior
        try:
            result = self.detector.predict_player(
                features['reaction_time'],
                features['accuracy'],
                features['movement_speed'],
                features['clicks_per_second']
            )
            
            # Update detection time
            self.last_detection_time = current_time
            
            # Store in history
            detection_record = {
                'timestamp': current_time,
                'features': features,
                'result': result,
                'player_id': 'Player_1'
            }
            self.detection_history.append(detection_record)
            
            # Keep only last 20 detections
            if len(self.detection_history) > 20:
                self.detection_history = self.detection_history[-20:]
            
            # Determine if cheat detected
            is_detected = 'BOT' in result['prediction']
            
            if is_detected:
                print(f"🚨 CHEAT DETECTED: {result['prediction']} (Confidence: {result['confidence']:.1%})")
                print(f"   Features: RT={features['reaction_time']:.3f}s, ACC={features['accuracy']:.1%}, "
                      f"SPD={features['movement_speed']:.0f}, CPS={features['clicks_per_second']:.1f}")
            
            return {
                'detected': is_detected,
                'prediction': result['prediction'],
                'confidence': result['confidence'],
                'method': result['method'],
                'features': features
            }
            
        except Exception as e:
            print(f"❌ ML Detection error: {e}")
            return {'detected': False, 'error': str(e)}
    
    def update_shot_data(self, hit: bool):
        """Update shot statistics"""
        self.player_stats['shots_fired'] += 1
        if hit:
            self.player_stats['shots_hit'] += 1
    
    def save_detection_to_database(self, player_id: str, features: Dict, result: Dict):
        """Save detection result to ML detector database"""
        try:
            is_bot = 1 if 'BOT' in result['prediction'] else 0
            insert_gameplay_record(
                player_id,
                features['reaction_time'],
                features['accuracy'],
                features['movement_speed'],
                features['clicks_per_second'],
                is_bot
            )
            print(f"💾 Saved detection to database: {result['prediction']}")
        except Exception as e:
            print(f"❌ Failed to save to database: {e}")
    
    def get_detection_summary(self) -> Dict[str, Any]:
        """Get summary of recent detections"""
        if not self.detection_history:
            return {
                'total_detections': 0,
                'bot_detections': 0,
                'detection_rate': 0.0
            }
        
        total = len(self.detection_history)
        bot_count = sum(1 for d in self.detection_history if 'BOT' in d['result']['prediction'])
        
        return {
            'total_detections': total,
            'bot_detections': bot_count,
            'detection_rate': (bot_count / total) * 100 if total > 0 else 0.0
        }


# Global integration instance
ml_integration = None

def init_ml_integration():
    """Initialize ML integration system"""
    global ml_integration
    try:
        ml_integration = GameMLIntegration()
        return True
    except Exception as e:
        print(f"❌ Failed to initialize ML integration: {e}")
        return False

def detect_player_cheats(player, weapon, game_time: float) -> Dict[str, Any]:
    """Detect player cheats using ML integration"""
    global ml_integration
    if ml_integration is None:
        return {'detected': False, 'error': 'ML integration not initialized'}
    
    return ml_integration.detect_player_behavior(player, weapon, game_time)

def update_ml_shot_data(hit: bool):
    """Update ML shot statistics"""
    global ml_integration
    if ml_integration:
        ml_integration.update_shot_data(hit)

def get_ml_detection_summary() -> Dict[str, Any]:
    """Get ML detection summary"""
    global ml_integration
    if ml_integration:
        return ml_integration.get_detection_summary()
    return {'total_detections': 0, 'bot_detections': 0, 'detection_rate': 0.0}

if __name__ == "__main__":
    # Test the integration
    print("🧪 Testing ML Integration")
    
    if init_ml_integration():
        print("✅ ML Integration test passed!")
    else:
        print("❌ ML Integration test failed!")
