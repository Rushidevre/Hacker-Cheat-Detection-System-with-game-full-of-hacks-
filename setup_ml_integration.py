#!/usr/bin/env python3
"""
Setup script for ML Integration with Tank Game
Ensures gamebot-detector is properly configured
"""

import os
import sys
import subprocess
import sqlite3

def check_gamebot_detector():
    """Check if gamebot-detector folder exists and has required files"""
    print("🔍 Checking gamebot-detector folder...")
    
    required_files = [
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
        'joblib'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {missing_packages}")
        print("💡 Install with: pip install flask numpy pandas scikit-learn joblib")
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

def check_database():
    """Check if database exists and has data"""
    print("🔍 Checking database...")
    
    db_path = os.path.join(os.path.dirname(__file__), 'gamebot-detector', 'database.db')
    
    if not os.path.exists(db_path):
        print("❌ Database not found")
        print("💡 Generate data with: cd gamebot-detector && python bot_simulator.py")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM gameplay")
        count = cursor.fetchone()[0]
        
        conn.close()
        
        if count == 0:
            print("❌ Database is empty")
            print("💡 Generate data with: cd gamebot-detector && python bot_simulator.py")
            return False
        
        print(f"✅ Database found with {count} records")
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_integration():
    """Test the ML integration"""
    print("🧪 Testing ML integration...")
    
    try:
        # Test import
        sys.path.append(os.path.join(os.path.dirname(__file__), 'gamebot-detector'))
        from model import BotDetector
        
        # Test detector
        detector = BotDetector()
        
        # Test prediction
        result = detector.predict_player(0.05, 0.98, 1100, 14)
        
        print(f"✅ Integration test passed!")
        print(f"   Test result: {result['prediction']} ({result['confidence']:.1%})")
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("🤖 ML INTEGRATION SETUP FOR TANK GAME")
    print("=" * 60)
    
    checks = [
        ("gamebot-detector folder", check_gamebot_detector),
        ("Python dependencies", check_dependencies),
        ("ML model", check_model),
        ("Database", check_database),
        ("Integration test", test_integration)
    ]
    
    all_passed = True
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}:")
        if not check_func():
            all_passed = False
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("\n🚀 Ready to run the game with ML integration:")
        print("   python game.py")
        print("\n🎮 Game Features:")
        print("   ✅ Dual anti-cheat system (existing + ML)")
        print("   ✅ Real-time bot detection")
        print("   ✅ Database logging")
        print("   ✅ ML confidence scoring")
        print("   ✅ Rule-based + ML detection")
        
    else:
        print("❌ SETUP INCOMPLETE!")
        print("\n🔧 To fix issues:")
        print("1. Make sure gamebot-detector folder exists")
        print("2. Install dependencies: pip install flask numpy pandas scikit-learn joblib")
        print("3. Generate data: cd gamebot-detector && python bot_simulator.py")
        print("4. Train model: cd gamebot-detector && python train_model.py")
        print("5. Run this setup again")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
