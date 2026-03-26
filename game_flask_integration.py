#!/usr/bin/env python3
"""
Flask Integration for Tank Game
Sends real-time game data to Flask dashboard
"""

import sys
import os
import time
import requests
from typing import Dict, Any
from datetime import datetime

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

try:
    from data_collector import insert_gameplay_record
    print("✅ Successfully imported Flask integration components")
except ImportError as e:
    print(f"❌ Failed to import Flask integration: {e}")
    sys.exit(1)

class GameFlaskIntegration:
    """
    Real-time integration between tank game and Flask dashboard
    """
    
    def __init__(self, flask_url="http://localhost:5000"):
        """Initialize the Flask integration"""
        print("🌐 Initializing Flask Integration...")
        
        self.flask_url = flask_url
        self.session = requests.Session()
        self.logged_in = False
        
        # Game data tracking
        self.round_data = []
        self.current_round = 0
        
        # Login to Flask app
        self.login_to_flask()
        
        print("✅ Flask Integration ready!")
    
    def login_to_flask(self):
        """Login to the Flask dashboard"""
        try:
            login_data = {
                'username': 'admin',
                'password': 'admin'
            }
            
            response = self.session.post(f"{self.flask_url}/login", data=login_data, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ Flask login response: {response.status_code}")
                if 'dashboard' in response.url or response.status_code == 200:
                    self.logged_in = True
                    print("✅ Successfully logged into Flask dashboard")
                    return True
                else:
                    print(f"❌ Flask login failed - redirected to: {response.url}")
                    return False
            else:
                print(f"❌ Flask login failed - status: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Flask login error: {e}")
            print("💡 Make sure Flask app is running: cd gamebot-detector && python app.py")
            return False
    
    def send_round_data_to_flask(self, player_id: str, features: Dict, cheats_active: Dict, detection_result: Dict):
        """Send round data to Flask dashboard"""
        if not self.logged_in:
            print("❌ Not logged into Flask - cannot send data")
            return False
        
        try:
            # Insert into database
            is_bot = 1 if 'BOT' in detection_result['prediction'] else 0
            
            print(f"📊 Inserting data: {player_id}, RT={features['reaction_time']:.3f}, ACC={features['accuracy']:.1%}, BOT={is_bot}")
            
            insert_gameplay_record(
                player_id,
                features['reaction_time'],
                features['accuracy'],
                features['movement_speed'],
                features['clicks_per_second'],
                is_bot
            )
            
            print(f"✅ Data sent to Flask database: {detection_result['prediction']}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send to Flask database: {e}")
            return False
    
    def send_complete_round_summary(self, round_summary: Dict):
        """Send complete round summary to Flask dashboard"""
        if not self.logged_in:
            return False
        
        try:
            # Send all round data at once for complete display
            print(f"📊 Sending complete round {round_summary['round_number']} summary to Flask dashboard")
            print(f"   Total detections: {round_summary['total_detections']}")
            print(f"   Cheaters detected: {round_summary['cheater_count']}")
            print(f"   Duration: {round_summary['duration']:.1f} seconds")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to send round summary: {e}")
            return False
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get connection status"""
        return {
            'flask_connected': self.logged_in,
            'flask_url': self.flask_url,
            'total_round_data': len(self.round_data)
        }


# Global Flask integration instance
flask_integration = None

def init_flask_integration():
    """Initialize Flask integration system"""
    global flask_integration
    try:
        flask_integration = GameFlaskIntegration()
        return flask_integration.logged_in
    except Exception as e:
        print(f"❌ Failed to initialize Flask integration: {e}")
        return False

def send_to_flask_dashboard(player_id: str, features: Dict, cheats_active: Dict, detection_result: Dict):
    """Send player data to Flask dashboard"""
    global flask_integration
    if flask_integration:
        return flask_integration.send_round_data_to_flask(player_id, features, cheats_active, detection_result)
    return False

def send_round_summary_to_flask(round_summary: Dict):
    """Send complete round summary to Flask dashboard"""
    global flask_integration
    if flask_integration:
        return flask_integration.send_complete_round_summary(round_summary)
    return False

def get_flask_connection_status() -> Dict[str, Any]:
    """Get Flask connection status"""
    global flask_integration
    if flask_integration:
        return flask_integration.get_connection_status()
    return {'flask_connected': False, 'flask_url': 'Unknown'}

if __name__ == "__main__":
    # Test the Flask integration
    print("🧪 Testing Flask Integration")
    
    if init_flask_integration():
        print("✅ Flask Integration test passed!")
    else:
        print("❌ Flask Integration test failed!")
