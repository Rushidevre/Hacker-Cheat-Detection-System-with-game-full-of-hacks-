#!/usr/bin/env python3
"""
Real-time Round System for Tank Game
Integrates with gamebot-detector for live dashboard monitoring
"""

import sys
import os
import time
import sqlite3
import threading
from typing import Dict, Any, List
from datetime import datetime

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

try:
    from model import BotDetector
    from data_collector import insert_gameplay_record, get_recent_records, get_stats
    print("✅ Successfully imported gamebot-detector components")
except ImportError as e:
    print(f"❌ Failed to import gamebot-detector: {e}")
    sys.exit(1)

class GameRoundSystem:
    """
    Real-time round system that sends game data to Flask dashboard
    """
    
    def __init__(self, round_duration=60, flask_url="http://localhost:5000"):
        """Initialize the round system"""
        print("🎮 Initializing Game Round System...")
        
        self.round_duration = round_duration  # seconds
        self.flask_url = flask_url
        self.current_round = 0
        self.round_start_time = 0
        self.round_active = False
        self.game_data = []
        
        # Initialize bot detector
        self.detector = BotDetector()
        
        # Player tracking
        self.players = {}
        self.detection_history = []
        
        print("✅ Game Round System ready!")
    
    def start_new_round(self):
        """Start a new game round"""
        self.current_round += 1
        self.round_start_time = time.time()
        self.round_active = True
        self.game_data = []
        self.detection_history = []
        
        print(f"🎯 ROUND {self.current_round} STARTED!")
        print(f"⏱️ Duration: {self.round_duration} seconds")
        print(f"📊 Real-time monitoring active")
        
        return {
            'round_number': self.current_round,
            'start_time': self.round_start_time,
            'duration': self.round_duration,
            'status': 'ACTIVE'
        }
    
    def end_round(self):
        """End the current round"""
        if not self.round_active:
            return None
        
        self.round_active = False
        round_end_time = time.time()
        actual_duration = round_end_time - self.round_start_time
        
        # Generate round summary
        summary = self.generate_round_summary(actual_duration)
        
        print(f"🏁 ROUND {self.current_round} ENDED!")
        print(f"⏱️ Actual duration: {actual_duration:.1f} seconds")
        print(f"📊 Total detections: {summary['total_detections']}")
        print(f"🤖 Cheaters detected: {summary['cheater_count']}")
        
        return summary
    
    def is_round_active(self):
        """Check if current round is still active"""
        if not self.round_active:
            return False
        
        elapsed = time.time() - self.round_start_time
        if elapsed >= self.round_duration:
            self.end_round()
            return False
        
        return True
    
    def get_round_time_remaining(self):
        """Get time remaining in current round"""
        if not self.round_active:
            return 0
        
        elapsed = time.time() - self.round_start_time
        remaining = max(0, self.round_duration - elapsed)
        return remaining
    
    def add_player_data(self, player_id: str, features: Dict[str, float], cheats_active: Dict[str, bool]):
        """Add player data for real-time monitoring"""
        if not self.round_active:
            return
        
        # Detect cheats using ML model
        detection_result = self.detector.predict_player(
            features['reaction_time'],
            features['accuracy'],
            features['movement_speed'],
            features['clicks_per_second']
        )
        
        # Check if any cheats are active (rule-based detection)
        any_cheats_active = any(cheats_active.values())
        if any_cheats_active:
            detection_result = {
                'prediction': 'BOT (Rule Based)',
                'confidence': 0.98,
                'method': 'Rule-based',
                'features': features
            }
        
        # Create player data record
        player_data = {
            'timestamp': time.time(),
            'round': self.current_round,
            'player_id': player_id,
            'features': features,
            'cheats_active': cheats_active,
            'detection_result': detection_result,
            'is_cheater': 'BOT' in detection_result['prediction']
        }
        
        # Add to game data
        self.game_data.append(player_data)
        self.detection_history.append(player_data)
        
        # Save to database immediately for real-time dashboard
        self.save_to_database(player_data)
        
        # Print real-time detection
        if player_data['is_cheater']:
            active_cheats = [k for k, v in cheats_active.items() if v]
            print(f"🚨 REAL-TIME DETECTION - Player {player_id}")
            print(f"   Round: {self.current_round}")
            print(f"   Cheats: {', '.join(active_cheats)}")
            print(f"   Method: {detection_result['method']}")
            print(f"   Confidence: {detection_result['confidence']:.1%}")
            print(f"   Features: RT={features['reaction_time']:.3f}s, ACC={features['accuracy']:.1%}")
        
        return player_data
    
    def save_to_database(self, player_data: Dict):
        """Save player data to database for real-time dashboard"""
        try:
            is_bot = 1 if player_data['is_cheater'] else 0
            
            insert_gameplay_record(
                player_data['player_id'],
                player_data['features']['reaction_time'],
                player_data['features']['accuracy'],
                player_data['features']['movement_speed'],
                player_data['features']['clicks_per_second'],
                is_bot
            )
            
        except Exception as e:
            print(f"❌ Failed to save to database: {e}")
    
    def generate_round_summary(self, duration: float) -> Dict:
        """Generate summary of the completed round"""
        total_players = len(set(data['player_id'] for data in self.game_data))
        total_detections = len(self.game_data)
        cheaters = set()
        
        for data in self.game_data:
            if data['is_cheater']:
                cheaters.add(data['player_id'])
        
        # Get cheat statistics
        cheat_stats = {}
        for data in self.game_data:
            for cheat, active in data['cheats_active'].items():
                if active:
                    cheat_stats[cheat] = cheat_stats.get(cheat, 0) + 1
        
        return {
            'round_number': self.current_round,
            'duration': duration,
            'total_players': total_players,
            'total_detections': total_detections,
            'cheater_count': len(cheaters),
            'cheaters': list(cheaters),
            'cheat_statistics': cheat_stats,
            'detection_rate': (len(cheaters) / total_players * 100) if total_players > 0 else 0
        }
    
    def get_real_time_stats(self) -> Dict:
        """Get real-time statistics for current round"""
        if not self.round_active:
            return {'status': 'INACTIVE'}
        
        recent_data = [data for data in self.game_data 
                      if time.time() - data['timestamp'] < 10]  # Last 10 seconds
        
        current_players = set(data['player_id'] for data in recent_data)
        recent_cheaters = set(data['player_id'] for data in recent_data if data['is_cheater'])
        
        return {
            'status': 'ACTIVE',
            'round_number': self.current_round,
            'time_remaining': self.get_round_time_remaining(),
            'current_players': len(current_players),
            'recent_detections': len(recent_data),
            'active_cheaters': len(recent_cheaters),
            'total_detections_this_round': len(self.game_data)
        }


# Global round system instance
round_system = None

def init_round_system(round_duration=60):
    """Initialize the round system"""
    global round_system
    try:
        round_system = GameRoundSystem(round_duration)
        return True
    except Exception as e:
        print(f"❌ Failed to initialize round system: {e}")
        return False

def start_new_round():
    """Start a new game round"""
    global round_system
    if round_system:
        return round_system.start_new_round()
    return None

def end_current_round():
    """End the current round"""
    global round_system
    if round_system:
        return round_system.end_round()
    return None

def add_real_time_player_data(player_id: str, features: Dict, cheats_active: Dict):
    """Add real-time player data"""
    global round_system
    if round_system:
        return round_system.add_player_data(player_id, features, cheats_active)
    return None

def get_real_time_dashboard_stats():
    """Get real-time statistics for dashboard"""
    global round_system
    if round_system:
        return round_system.get_real_time_stats()
    return {'status': 'NO_SYSTEM'}

if __name__ == "__main__":
    # Test the round system
    print("🧪 Testing Game Round System")
    
    if init_round_system(30):  # 30 second test round
        print("✅ Round System test passed!")
        
        # Start a test round
        round_info = start_new_round()
        print(f"Started round: {round_info}")
        
        # Simulate some player data
        test_features = {
            'reaction_time': 0.05,
            'accuracy': 0.98,
            'movement_speed': 1100,
            'clicks_per_second': 12
        }
        
        test_cheats = {
            'speed_hack': True,
            'aimbot': False,
            'rapid_fire': False
        }
        
        # Add test data
        add_real_time_player_data('TestPlayer', test_features, test_cheats)
        
        # Get stats
        stats = get_real_time_dashboard_stats()
        print(f"Real-time stats: {stats}")
        
    else:
        print("❌ Round System test failed!")
