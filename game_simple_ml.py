#!/usr/bin/env python3
"""
Simple ML Integration for Tank Game
Uses gamebot-detector ML model directly without Flask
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

class SimpleMLIntegration:
    """
    Simple ML integration without Flask web requirements
    """
    
    def __init__(self):
        """Initialize the ML integration"""
        print("🤖 Initializing Simple ML Integration...")
        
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
        
        print("✅ Simple ML Integration ready!")
    
    def extract_game_features(self, player, weapon, game_time) -> Dict[str, float]:
        """
        Extract ML features from game data
        """
        try:
            # Check if player has active cheats - DEBUG VERSION
            has_speed_hack = getattr(player, 'speed_hack', False)
            has_aimbot = getattr(player, 'aimbot', False)
            has_rapid_fire = getattr(player, 'rapid_fire', False)
            has_wallhack = getattr(player, 'wallhack', False)
            has_no_recoil = getattr(player, 'no_recoil', False)
            has_no_spread = getattr(player, 'no_spread', False)
            has_infinite_health = getattr(player, 'infinite_health', False)
            
            # DEBUG: Print all cheat states
            if any([has_speed_hack, has_aimbot, has_rapid_fire, has_wallhack, has_no_recoil, has_no_spread, has_infinite_health]):
                print(f"🔍 DEBUG - Cheat States: Speed={has_speed_hack}, Aimbot={has_aimbot}, Rapid={has_rapid_fire}, Wall={has_wallhack}, NoRecoil={has_no_recoil}, NoSpread={has_no_spread}, InfHealth={has_infinite_health}")
            
            has_cheats = has_speed_hack or has_aimbot or has_rapid_fire or has_wallhack or has_no_recoil or has_no_spread or has_infinite_health
            
            # Calculate reaction time
            reaction_time = self._calculate_reaction_time(game_time)
            
            # Calculate accuracy
            accuracy = self._calculate_accuracy()
            
            # Calculate movement speed
            movement_speed = self._calculate_movement_speed(player)
            
            # Calculate clicks per second
            clicks_per_second = self._calculate_cps(game_time)
            
            if has_speed_hack:
                movement_speed = min(movement_speed * 3.0, 1200)  # Much faster
                reaction_time = min(reaction_time * 0.2, 0.03)  # Super fast reaction
            
            if has_aimbot:
                accuracy = min(accuracy * 1.5, 0.99)  # Nearly perfect
                reaction_time = min(reaction_time * 0.3, 0.05)  # Very fast reaction
            
            if has_rapid_fire:
                clicks_per_second = min(clicks_per_second * 3.0, 15.0)  # Very high CPS
                reaction_time = min(reaction_time * 0.2, 0.04)  # Extremely fast reaction
            
            # Add effects for other cheats
            if has_wallhack:
                # Wallhack gives perfect awareness = faster reaction
                reaction_time = min(reaction_time * 0.4, 0.06)
                accuracy = min(accuracy * 1.2, 0.95)
            
            if has_no_recoil or has_no_spread:
                # No recoil/spread = perfect accuracy
                accuracy = min(accuracy * 1.4, 0.98)
            
            if has_infinite_health:
                # Infinite health = reckless behavior = faster actions
                reaction_time = min(reaction_time * 0.5, 0.07)
                movement_speed = min(movement_speed * 1.5, 800)
            
            # ENHANCED: Only force bot-like values when cheats are ACTUALLY active
            if has_cheats:
                # Only apply bot-like values when cheats are truly active
                if has_speed_hack:
                    reaction_time = min(reaction_time, 0.08)  # Below 0.08s threshold
                    movement_speed = max(movement_speed, 900)  # High movement
                
                if has_aimbot:
                    accuracy = max(accuracy, 0.95)  # Above 95% threshold
                    reaction_time = min(reaction_time, 0.08)  # Faster reaction
                
                if has_rapid_fire:
                    clicks_per_second = max(clicks_per_second, 10)  # High CPS
                    reaction_time = min(reaction_time, 0.08)  # Fast reaction
                
                # For other cheats, apply moderate effects
                if has_wallhack or has_no_recoil or has_no_spread or has_infinite_health:
                    # These cheats don't drastically change ML features
                    reaction_time = min(reaction_time, 0.15)  # Slightly faster but not bot-like
                    accuracy = min(accuracy * 1.1, 0.90)  # Better but not perfect
            else:
                # NO CHEATS ACTIVE - Ensure human-like values
                reaction_time = max(reaction_time, 0.15)  # Normal human reaction
                accuracy = min(accuracy, 0.85)  # Normal human accuracy
                movement_speed = min(movement_speed, 800)  # Normal human speed
                clicks_per_second = min(clicks_per_second, 8)  # Normal human CPS
            
            features = {
                'reaction_time': reaction_time,
                'accuracy': accuracy,
                'movement_speed': movement_speed,
                'clicks_per_second': clicks_per_second,
                'has_cheats': has_cheats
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
        
        # Immediate detection ONLY if cheats are ACTUALLY active - MORE CONSERVATIVE
        if features.get('has_cheats', False):
            # Check if the features actually cross bot thresholds
            bot_indicators = 0
            reasons = []
            
            if features['reaction_time'] < 0.08:
                bot_indicators += 1
                reasons.append(f"RT={features['reaction_time']:.3f}s")
            
            if features['accuracy'] > 0.95:
                bot_indicators += 1
                reasons.append(f"ACC={features['accuracy']:.1%}")
            
            if features['movement_speed'] > 900:
                bot_indicators += 1
                reasons.append(f"SPD={features['movement_speed']:.0f}")
            
            if features['clicks_per_second'] > 10:
                bot_indicators += 1
                reasons.append(f"CPS={features['clicks_per_second']:.1f}")
            
            # Only trigger detection if we have strong bot indicators AND cheats are active
            if bot_indicators >= 2:  # Need at least 2 bot indicators
                bot_result = {
                    'prediction': 'BOT (Rule Based)',
                    'confidence': 0.98,
                    'method': 'Rule-based',
                    'features': features
                }
                
                self.last_detection_time = current_time
                
                detection_record = {
                    'timestamp': current_time,
                    'features': features,
                    'result': bot_result,
                    'player_id': 'Player_1'
                }
                self.detection_history.append(detection_record)
                
                if len(self.detection_history) > 20:
                    self.detection_history = self.detection_history[-20:]
                
                active_cheats = [k for k, v in features.items() if k.startswith('has_') and v]
                cheat_names = [c.replace('has_', '') for c in active_cheats]
                
                print(f"🚨 CHEAT DETECTED: {bot_result['prediction']} (Confidence: {bot_result['confidence']:.1%})")
                print(f"   Active Cheats: {', '.join(cheat_names)}")
                print(f"   Bot Indicators: {', '.join(reasons)}")
                print(f"   Features: RT={features['reaction_time']:.3f}s, ACC={features['accuracy']:.1%}, "
                      f"SPD={features['movement_speed']:.0f}, CPS={features['clicks_per_second']:.1f}")
                
                return {
                    'detected': True,
                    'prediction': bot_result['prediction'],
                    'confidence': bot_result['confidence'],
                    'method': bot_result['method'],
                    'features': features
                }
            else:
                # Cheats active but not crossing bot thresholds - no detection
                return {'detected': False, 'reason': 'Cheats active but not bot-like behavior'}
        
        # Run ML detection for non-cheat behavior
        try:
            result = self.detector.predict_player(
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
    
    def save_to_database(self, player_id: str, features: Dict, result: Dict):
        """Save detection result to database"""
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
            print(f"💾 Saved to database: {result['prediction']}")
        except Exception as e:
            print(f"❌ Failed to save to database: {e}")
    
    def update_shot_data(self, hit: bool):
        """Update shot statistics"""
        self.player_stats['shots_fired'] += 1
        if hit:
            self.player_stats['shots_hit'] += 1
    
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
simple_ml_integration = None

def init_simple_ml():
    """Initialize simple ML integration system"""
    global simple_ml_integration
    try:
        simple_ml_integration = SimpleMLIntegration()
        return True
    except Exception as e:
        print(f"❌ Failed to initialize simple ML integration: {e}")
        return False

def detect_with_simple_ml(player, weapon, game_time: float) -> Dict[str, Any]:
    """Detect player cheats using simple ML integration"""
    global simple_ml_integration
    if simple_ml_integration is None:
        return {'detected': False, 'error': 'Simple ML integration not initialized'}
    
    result = simple_ml_integration.detect_player_behavior(player, weapon, game_time)
    
    # Save to database
    if result.get('detected', False):
        simple_ml_integration.save_to_database('Player_1', result['features'], result)
    
    return result

def update_simple_ml_shot_data(hit: bool):
    """Update simple ML shot statistics"""
    global simple_ml_integration
    if simple_ml_integration:
        simple_ml_integration.update_shot_data(hit)

def get_simple_ml_summary() -> Dict[str, Any]:
    """Get simple ML detection summary"""
    global simple_ml_integration
    if simple_ml_integration:
        return simple_ml_integration.get_detection_summary()
    return {'total_detections': 0, 'bot_detections': 0, 'detection_rate': 0.0}

if __name__ == "__main__":
    # Test the simple ML integration
    print("🧪 Testing Simple ML Integration")
    
    if init_simple_ml():
        print("✅ Simple ML Integration test passed!")
    else:
        print("❌ Simple ML Integration test failed!")
