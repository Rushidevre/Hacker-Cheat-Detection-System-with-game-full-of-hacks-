#!/usr/bin/env python3
"""
Setup script for Web Integration with Tank Game
Ensures Flask app is running and game can connect
"""

import os
import sys
import subprocess
import time
import requests

def check_flask_app():
    """Check if Flask app is running"""
    print("🔍 Checking Flask app...")
    
    try:
        response = requests.get("http://localhost:5000/login", timeout=5)
        if response.status_code == 200:
            print("✅ Flask app is running")
            return True
    except:
        pass
    
    print("❌ Flask app is not running")
    return False

def start_flask_app():
    """Start the Flask app in background"""
    print("🚀 Starting Flask app...")
    
    flask_dir = os.path.join(os.path.dirname(__file__), 'gamebot-detector')
    app_file = os.path.join(flask_dir, 'app.py')
    
    if not os.path.exists(app_file):
        print(f"❌ Flask app not found at: {app_file}")
        return False
    
    try:
        # Start Flask app in background
        subprocess.Popen([
            sys.executable, 'app.py'
        ], cwd=flask_dir, creationflags=subprocess.CREATE_NEW_CONSOLE)
        
        # Wait for app to start
        print("⏳ Waiting for Flask app to start...")
        for i in range(10):
            time.sleep(1)
            try:
                response = requests.get("http://localhost:5000/login", timeout=2)
                if response.status_code == 200:
                    print("✅ Flask app started successfully")
                    return True
            except:
                pass
        
        print("❌ Flask app failed to start")
        return False
        
    except Exception as e:
        print(f"❌ Failed to start Flask app: {e}")
        return False

def check_gamebot_detector():
    """Check if gamebot-detector folder exists and has required files"""
    print("🔍 Checking gamebot-detector folder...")
    
    required_files = [
        'app.py',
        'model.py',
        'data_collector.py', 
        'train_model.py',
        'requirements.txt'
    ]
    
    detector_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector')
    
    if not os.path.exists(detector_path):
        print(f"❌ gamebot-detector folder not found at: {detector_path}")
        return False
    
    print(f"✅ gamebot-detector folder found")
    
    missing_files = []
    for file in required_files:
        file_path = os.path.join(detector_path, file)
        if not os.path.exists(file_path):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print(f"✅ All required files present")
    return True

def check_dependencies():
    """Check if required Python packages are installed"""
    print("🔍 Checking Python dependencies...")
    
    required_packages = [
        'flask',
        'numpy', 
        'pandas',
        'scikit-learn',
        'joblib',
        'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {missing_packages}")
        print("💡 Install with: pip install flask numpy pandas scikit-learn joblib requests")
        return False
    
    print("✅ All dependencies installed")
    return True

def check_model():
    """Check if ML model is trained and available"""
    print("🔍 Checking ML model...")
    
    model_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector', 'model.pkl')
    
    if not os.path.exists(model_path):
        print("❌ ML model not found")
        print("💡 Train model with: cd gamebot-detector && python train_model.py")
        return False
    
    print("✅ ML model found")
    return True

def test_web_integration():
    """Test the web integration"""
    print("🧪 Testing Web integration...")
    
    try:
        # Test import
        sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))
        from game_web_integration import GameWebIntegration
        
        # Test integration
        integration = GameWebIntegration()
        
        if integration.logged_in:
            print(f"✅ Web integration test passed!")
            print(f"   Flask connected: {integration.logged_in}")
            return True
        else:
            print(f"❌ Web integration test failed: Not logged in")
            return False
        
    except Exception as e:
        print(f"❌ Web integration test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("🌐 WEB INTEGRATION SETUP FOR TANK GAME")
    print("=" * 60)
    
    checks = [
        ("gamebot-detector folder", check_gamebot_detector),
        ("Python dependencies", check_dependencies),
        ("ML model", check_model),
        ("Flask app running", check_flask_app),
        ("Web integration test", test_web_integration)
    ]
    
    all_passed = True
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}:")
        if not check_func():
            all_passed = False
            if check_name == "Flask app running":
                print("🔧 Attempting to start Flask app...")
                if start_flask_app():
                    continue
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("\n🚀 Ready to run the game with web integration:")
        print("   1. Keep Flask app running (http://localhost:5000)")
        print("   2. Run game: python game.py")
        print("   3. Open dashboard: http://localhost:5000/dashboard")
        print("\n🎮 Game Features:")
        print("   ✅ Dual anti-cheat system (existing + web)")
        print("   ✅ Real-time web dashboard updates")
        print("   ✅ Database logging to Flask app")
        print("   ✅ Live cheat detection in browser")
        
    else:
        print("❌ SETUP INCOMPLETE!")
        print("\n🔧 To fix issues:")
        print("1. Make sure gamebot-detector folder exists")
        print("2. Install dependencies: pip install flask numpy pandas scikit-learn joblib requests")
        print("3. Generate data: cd gamebot-detector && python bot_simulator.py")
        print("4. Train model: cd gamebot-detector && python train_model.py")
        print("5. Start Flask app: cd gamebot-detector && python app.py")
        print("6. Run this setup again")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
