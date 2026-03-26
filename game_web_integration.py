#!/usr/bin/env python3
"""
Real-time Web Integration for Tank Game
Connects game with gamebot-detector Flask dashboard
"""

import sys
import os
import time
import json
import threading
import requests
from typing import Dict, Any
from datetime import datetime

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

try:
    from model import BotDetector
    from data_collector import insert_gameplay_record
    print("✅ Successfully imported web integration components")
except ImportError as e:
    print(f"❌ Failed to import web integration: {e}")
    sys.exit(1)

class GameWebIntegration:
    """
    Real-time integration between tank game and Flask web dashboard
    """
    
    def __init__(self, flask_url="http://localhost:5000"):
        """Initialize the web integration"""
        print("🌐 Initializing Web Integration...")
        
        self.flask_url = flask_url
        self.session = requests.Session()
        self.logged_in = False
        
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
        
        # Login to Flask app
        self.login_to_flask()
        
        print("✅ Web Integration ready!")
    
    def login_to_flask(self):
        """Login to the Flask dashboard"""
        try:
            login_data = {
                'username': 'admin',
                'password': 'admin'
            }
            
            response = self.session.post(f"{self.flask_url}/login", data=login_data)
            
            if response.status_code == 200 and 'dashboard' in response.url:
                self.logged_in = True
                print("✅ Successfully logged into Flask dashboard")
                return True
            else:
                print("❌ Failed to login to Flask dashboard")
                return False
                
        except Exception as e:
            print(f"❌ Flask login error: {e}")
            print("💡 Make sure Flask app is running: cd gamebot-detector && python app.py")
            return False
    
    def extract_game_features(self, player, weapon, game_time) -> Dict[str, float]:
        """
        Extract ML features from game data
        """
        try:
            # Check if player has active cheats
            has_speed_hack = getattr(player, 'speed_hack', False)
            has_aimbot = getattr(player, 'aimbot', False)
            has_rapid_fire = getattr(player, 'rapid_fire', False)
            
            # Calculate reaction time
            reaction_time = self._calculate_reaction_time(game_time)
            
            # Calculate accuracy
            accuracy = self._calculate_accuracy()
            
            # Calculate movement speed
            movement_speed = self._calculate_movement_speed(player)
            
            # Calculate clicks per second
            clicks_per_second = self._calculate_cps(game_time)
            
            # Adjust features based on active cheats
            if has_speed_hack:
                movement_speed = min(movement_speed * 2.5, 1100)
                reaction_time = min(reaction_time * 0.3, 0.05)
            
            if has_aimbot:
                accuracy = min(accuracy * 1.3, 0.98)
                reaction_time = min(reaction_time * 0.5, 0.08)
            
            if has_rapid_fire:
                clicks_per_second = min(clicks_per_second * 2.0, 14.0)
                reaction_time = min(reaction_time * 0.4, 0.06)
            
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
            
            if len(self.player_stats['reaction_times']) > 0:
                return sum(self.player_stats['reaction_times'][-5:]) / min(5, len(self.player_stats['reaction_times']))
        
        return 0.25
    
    def _calculate_accuracy(self) -> float:
        """Calculate shooting accuracy"""
        if self.player_stats['shots_fired'] > 0:
            return self.player_stats['shots_hit'] / self.player_stats['shots_fired']
        return 0.75
    
    def _calculate_movement_speed(self, player) -> float:
        """Calculate movement speed from player velocity"""
        try:
            speed = getattr(player, 'get_average_speed', lambda: 500.0)()
            self.player_stats['movement_samples'].append(speed)
            if len(self.player_stats['movement_samples']) > 10:
                self.player_stats['movement_samples'] = self.player_stats['movement_samples'][-10:]
            
            if self.player_stats['movement_samples']:
                return sum(self.player_stats['movement_samples']) / len(self.player_stats['movement_samples'])
            
        except:
            pass
        
        return 500.0
    
    def _calculate_cps(self, current_time: float) -> float:
        """Calculate clicks per second"""
        self.player_stats['click_times'].append(current_time)
        
        cutoff_time = current_time - 5.0
        self.player_stats['click_times'] = [t for t in self.player_stats['click_times'] if t > cutoff_time]
        
        if len(self.player_stats['click_times']) > 1:
            time_window = self.player_stats['click_times'][-1] - self.player_stats['click_times'][0]
            if time_window > 0:
                cps = (len(self.player_stats['click_times']) - 1) / time_window
                return min(cps, 20.0)
        
        return 5.0
    
    def send_to_flask_dashboard(self, player_id: str, features: Dict, result: Dict):
        """Send detection result to Flask dashboard"""
        if not self.logged_in:
            return False
        
        try:
            # Insert into database
            is_bot = 1 if 'BOT' in result['prediction'] else 0
            insert_gameplay_record(
                player_id,
                features['reaction_time'],
                features['accuracy'],
                features['movement_speed'],
                features['clicks_per_second'],
                is_bot
            )
            
            print(f"📊 Sent to Flask dashboard: {result['prediction']}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send to Flask dashboard: {e}")
            return False
    
    def detect_and_send_to_web(self, player, weapon, game_time: float) -> Dict[str, Any]:
        """
        Detect cheats and send results to Flask dashboard
        """
        current_time = time.time()
        
        # Check detection interval
        if current_time - self.last_detection_time < self.detection_interval:
            return {'detected': False, 'reason': 'Too soon for detection'}
        
        # Extract features from game data
        features = self.extract_game_features(player, weapon, game_time)
        
        # Initialize bot detector
        detector = BotDetector()
        
        # ENHANCED: Immediate detection if cheats are active
        if features.get('has_cheats', False):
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
            
            if len(self.detection_history) > 20:
                self.detection_history = self.detection_history[-20:]
            
            print(f"🚨 CHEAT DETECTED: {bot_result['prediction']} (Confidence: {bot_result['confidence']:.1%})")
            
            # Send to Flask dashboard
            self.send_to_flask_dashboard('Player_1', features, bot_result)
            
            return {
                'detected': True,
                'prediction': bot_result['prediction'],
                'confidence': bot_result['confidence'],
                'method': bot_result['method'],
                'features': features
            }
        
        # Run ML detection for non-cheat behavior
        try:
            result = detector.predict_player(
                features['reaction_time'],
                features['accuracy'],
                features['movement_speed'],
                features['clicks_per_second']
            )
            
            self.last_detection_time = current_time
            
            detection_record = {
                'timestamp': current_time,
                'features': features,
                'result': result,
                'player_id': 'Player_1'
            }
            self.detection_history.append(detection_record)
            
            if len(self.detection_history) > 20:
                self.detection_history = self.detection_history[-20:]
            
            is_detected = 'BOT' in result['prediction']
            
            if is_detected:
                print(f"🚨 CHEAT DETECTED: {result['prediction']} (Confidence: {result['confidence']:.1%})")
            
            # Send to Flask dashboard
            self.send_to_flask_dashboard('Player_1', features, result)
            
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
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get connection status"""
        return {
            'flask_connected': self.logged_in,
            'flask_url': self.flask_url,
            'total_detections': len(self.detection_history),
            'bot_detections': sum(1 for d in self.detection_history if 'BOT' in d['result']['prediction'])
        }


# Global web integration instance
web_integration = None

def init_web_integration():
    """Initialize web integration system"""
    global web_integration
    try:
        web_integration = GameWebIntegration()
        return web_integration.logged_in
    except Exception as e:
        print(f"❌ Failed to initialize web integration: {e}")
        return False

def detect_and_send_to_web(player, weapon, game_time: float) -> Dict[str, Any]:
    """Detect player cheats and send to Flask dashboard"""
    global web_integration
    if web_integration is None:
        return {'detected': False, 'error': 'Web integration not initialized'}
    
    return web_integration.detect_and_send_to_web(player, weapon, game_time)

def update_web_shot_data(hit: bool):
    """Update web shot statistics"""
    global web_integration
    if web_integration:
        web_integration.update_shot_data(hit)

def get_web_connection_status() -> Dict[str, Any]:
    """Get web connection status"""
    global web_integration
    if web_integration:
        return web_integration.get_connection_status()
    return {'flask_connected': False, 'flask_url': 'Unknown'}

if __name__ == "__main__":
    # Test the web integration
    print("🧪 Testing Web Integration")
    
    if init_web_integration():
        print("✅ Web Integration test passed!")
    else:
        print("❌ Web Integration test failed!")
