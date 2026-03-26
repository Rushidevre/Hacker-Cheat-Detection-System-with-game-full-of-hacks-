#!/usr/bin/env python3
"""
Real-time Dashboard Viewer for Gamebot Detector
Shows live game data and cheat detection results
"""

import sys
import os
import time
import sqlite3
from datetime import datetime

# Add the gamebot-detector to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))

try:
    from data_collector import get_recent_records, get_stats
    print("✅ Successfully imported dashboard components")
except ImportError as e:
    print(f"❌ Failed to import dashboard components: {e}")
    sys.exit(1)

class RealTimeDashboard:
    """
    Real-time dashboard that shows live game data
    """
    
    def __init__(self):
        """Initialize the dashboard"""
        print("🌐 Initializing Real-time Dashboard...")
        
        self.db_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector', 'database.db')
        self.running = True
        
        print("✅ Dashboard ready!")
    
    def clear_screen(self):
        """Clear the console screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def get_recent_activity(self, limit=10):
        """Get recent game activity from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT player_id, reaction_time, accuracy, movement_speed, 
                       clicks_per_second, is_bot, timestamp
                FROM gameplay
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            records = cursor.fetchall()
            conn.close()
            
            return records
        except Exception as e:
            print(f"❌ Error getting recent activity: {e}")
            return []
    
    def get_statistics(self):
        """Get current statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total records
            cursor.execute("SELECT COUNT(*) FROM gameplay")
            total_records = cursor.fetchone()[0]
            
            # Bot records
            cursor.execute("SELECT COUNT(*) FROM gameplay WHERE is_bot = 1")
            bot_records = cursor.fetchone()[0]
            
            # Human records
            cursor.execute("SELECT COUNT(*) FROM gameplay WHERE is_bot = 0")
            human_records = cursor.fetchone()[0]
            
            # Recent activity (last 60 seconds)
            cursor.execute('''
                SELECT COUNT(*) FROM gameplay 
                WHERE timestamp > datetime('now', '-60 seconds')
            ''')
            recent_activity = cursor.fetchone()[0]
            
            # Recent bots (last 60 seconds)
            cursor.execute('''
                SELECT COUNT(*) FROM gameplay 
                WHERE is_bot = 1 AND timestamp > datetime('now', '-60 seconds')
            ''')
            recent_bots = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_records': total_records,
                'bot_records': bot_records,
                'human_records': human_records,
                'recent_activity': recent_activity,
                'recent_bots': recent_bots,
                'bot_percentage': (bot_records / total_records * 100) if total_records > 0 else 0
            }
        except Exception as e:
            print(f"❌ Error getting statistics: {e}")
            return {}
    
    def format_record(self, record):
        """Format a database record for display"""
        player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot, timestamp = record
        
        status = "🤖 BOT" if is_bot == 1 else "👤 HUMAN"
        status_color = "🔴" if is_bot == 1 else "🟢"
        
        return f"{status_color} {player_id:12} | RT:{reaction_time:.3f}s | ACC:{accuracy:.1%} | SPD:{movement_speed:.0f} | CPS:{clicks_per_second:.1f} | {timestamp[-8:]} {status}"
    
    def display_dashboard(self):
        """Display the real-time dashboard"""
        self.clear_screen()
        
        print("=" * 80)
        print("🎮 REAL-TIME GAMEBOT DETECTOR DASHBOARD")
        print("=" * 80)
        print(f"🕐 Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Statistics
        stats = self.get_statistics()
        if stats:
            print("📊 STATISTICS:")
            print(f"   Total Records: {stats['total_records']}")
            print(f"   Bot Detections: {stats['bot_records']} ({stats['bot_percentage']:.1f}%)")
            print(f"   Human Players: {stats['human_records']}")
            print(f"   Recent Activity (60s): {stats['recent_activity']}")
            print(f"   Recent Bots (60s): {stats['recent_bots']}")
            print()
        
        # Recent Activity
        print("🔍 RECENT ACTIVITY (Last 10 Records):")
        print("-" * 80)
        print(f"{'PLAYER':12} | {'RT':7} | {'ACC':6} | {'SPD':5} | {'CPS':5} | {'TIME':8} | STATUS")
        print("-" * 80)
        
        recent_records = self.get_recent_activity(10)
        for record in recent_records:
            print(self.format_record(record))
        
        print()
        print("=" * 80)
        print("🔄 Refreshing every 5 seconds... (Press Ctrl+C to stop)")
        print("=" * 80)
    
    def run(self):
        """Run the real-time dashboard"""
        print("🚀 Starting Real-time Dashboard...")
        print("📊 This will show live game data and cheat detection results")
        print("🔄 Auto-refreshing every 5 seconds")
        print("⏹️ Press Ctrl+C to stop")
        print()
        
        try:
            while self.running:
                self.display_dashboard()
                time.sleep(5)  # Refresh every 5 seconds
        except KeyboardInterrupt:
            print("\n🛑 Dashboard stopped by user")
            self.running = False
        
        print("👋 Goodbye!")

if __name__ == "__main__":
    # Check if database exists
    db_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector', 'database.db')
    if not os.path.exists(db_path):
        print("❌ Database not found!")
        print("💡 Please run the game first to generate data")
        sys.exit(1)
    
    # Start dashboard
    dashboard = RealTimeDashboard()
    dashboard.run()
