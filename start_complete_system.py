#!/usr/bin/env python3
"""
Complete System Setup Script
Ensures Flask app and game are properly configured
"""

import os
import sys
import subprocess
import time
import sqlite3

def setup_database():
    """Setup the database properly"""
    print("🔧 Setting up database...")
    
    # Change to gamebot-detector directory
    detector_dir = os.path.join(os.path.dirname(__file__), 'gamebot-detector')
    os.chdir(detector_dir)
    
    # Remove old database
    if os.path.exists('database.db'):
        os.remove('database.db')
        print("   Removed old database")
    
    # Initialize database
    from data_collector import init_database
    init_database()
    
    # Verify table exists
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
    tables = cursor.fetchall()
    conn.close()
    
    if ('gameplay',) in tables:
        print("   ✅ Database setup complete!")
        return True
    else:
        print("   ❌ Database setup failed!")
        return False

def start_flask_app():
    """Start Flask app in background"""
    print("🚀 Starting Flask app...")
    
    detector_dir = os.path.join(os.path.dirname(__file__), 'gamebot-detector')
    
    try:
        # Start Flask app
        subprocess.Popen([
            sys.executable, 'app.py'
        ], cwd=detector_dir, creationflags=subprocess.CREATE_NEW_CONSOLE)
        
        # Wait for app to start
        print("   ⏳ Waiting for Flask app to start...")
        time.sleep(3)
        
        # Test connection
        import requests
        response = requests.get("http://localhost:5000/login", timeout=5)
        if response.status_code == 200:
            print("   ✅ Flask app started successfully!")
            return True
        else:
            print("   ❌ Flask app failed to start properly!")
            return False
            
    except Exception as e:
        print(f"   ❌ Failed to start Flask app: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("🎮 COMPLETE ANTI-CHEAT SYSTEM SETUP")
    print("=" * 60)
    
    # Step 1: Setup database
    if not setup_database():
        print("❌ SETUP FAILED - Database issue!")
        return
    
    # Step 2: Start Flask app
    if not start_flask_app():
        print("❌ SETUP FAILED - Flask app issue!")
        return
    
    print("\n" + "=" * 60)
    print("🎉 SETUP COMPLETE!")
    print("\n🚀 Your system is ready:")
    print("   1. Flask app is running on http://localhost:5000")
    print("   2. Database is properly initialized")
    print("   3. Game is ready to connect")
    print("\n📋 Next Steps:")
    print("   1. Open http://localhost:5000/dashboard")
    print("   2. Login with admin/admin")
    print("   3. Run: python game.py")
    print("   4. Test cheats with F1-F7 keys")
    print("   5. Watch real-time data on dashboard!")
    print("\n" + "=" * 60)
    
    # Ask if user wants to run the game
    try:
        response = input("\n🎮 Do you want to start the game now? (y/n): ")
        if response.lower() == 'y':
            print("🎮 Starting game...")
            os.chdir(os.path.dirname(__file__))
            subprocess.run([sys.executable, 'game.py'])
    except:
        print("\n💡 Run the game manually with: python game.py")

if __name__ == "__main__":
    main()
