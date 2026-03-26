# 🤖 ML Integration for Tank Game

Real-time integration between the tank game and the gamebot-detector ML system.

## 🎯 What This Does

- **Dual Detection**: Uses both existing anti-cheat AND your ML detector
- **Real-time Analysis**: Detects cheats every 2 seconds during gameplay
- **Database Logging**: Saves detection results to ML detector database
- **Feature Extraction**: Converts game data to ML-compatible format
- **Confidence Scoring**: Shows detection confidence from both systems

## 🚀 Quick Setup

### 1. Check Integration
```cmd
python setup_ml_integration.py
```

### 2. Run Game
```cmd
python game.py
```

## 🎮 How It Works

### **Data Extraction**
The game extracts these features for your ML detector:
- **Reaction Time**: Time between player shots
- **Accuracy**: Shooting hit percentage
- **Movement Speed**: Player velocity (scaled to 300-1200 range)
- **Clicks Per Second**: Mouse click frequency

### **Detection Process**
1. **Every 2 seconds**: Game checks player behavior
2. **Feature extraction**: Converts game data to ML format
3. **ML prediction**: Your detector analyzes the features
4. **Dual alerts**: Both systems show detection results
5. **Database logging**: Results saved to gamebot-detector database

### **Console Output**
```
🛡️ EXISTING SYSTEM: CHEAT DETECTED! Confidence: 0.892
🤖 ML DETECTOR: BOT (Rule Based) (Confidence: 95.0%, Method: Rule-based)
💾 Saved detection to database: BOT (Rule Based)
```

### **In-Game UI**
```
🛡️ ANTI-CHEAT
✅ ACTIVE
Detections: 3 (High: 1)

🤖 ML DETECTOR  
✅ CONNECTED
ML Detections: 2/5
```

## 🎯 Testing the System

### **Normal Play**
- Play normally (WASD + Mouse)
- No alerts should appear
- ML detector shows "HUMAN" results

### **Test Cheats**
Press these keys to activate cheats:
- **F1**: Speed hack → ML detects high movement speed
- **F2**: Aimbot → ML detects high accuracy
- **F7**: Infinite health → ML detects impossible behavior

### **Expected ML Results**
- **Clear Bot**: Reaction < 0.08s + Accuracy > 95% → "BOT (Rule Based)"
- **Suspicious**: Borderline stats → "BOT/HUMAN (ML - 60-80%)"
- **Normal**: Human-like stats → "HUMAN (ML - 90%+)"

## 📁 File Structure

```
d:\noob\hehe\
├── game.py                    # Main game (updated with ML integration)
├── game_ml_integration.py    # ML integration layer
├── setup_ml_integration.py   # Setup verification script
├── player.py                  # Player class
├── weapon.py                  # Weapon system
├── anti_cheat_system.py      # Existing anti-cheat
├── data_collector_standalone.py  # Data collection
├── 
└── gamebot-detector\          # Your ML detector
    ├── model.py               # BotDetector class
    ├── data_collector.py      # Database operations
    ├── train_model.py         # Model training
    ├── bot_simulator.py       # Data generation
    ├── database.db            # SQLite database
    ├── model.pkl              # Trained model
    └── requirements.txt       # Dependencies
```

## 🔧 Integration Details

### **Feature Mapping**
| Game Data | ML Feature | Range |
|-----------|------------|-------|
| Shot intervals | reaction_time | 0.01-0.5s |
| Hit/shot ratio | accuracy | 0.0-1.0 |
| Player velocity | movement_speed | 300-1200 |
| Click frequency | clicks_per_second | 3-15 |

### **Detection Flow**
```python
# 1. Extract features from game
features = extract_game_features(player, weapon, game_time)

# 2. Run ML detection
result = detector.predict_player(
    features['reaction_time'],
    features['accuracy'], 
    features['movement_speed'],
    features['clicks_per_second']
)

# 3. Handle result
if 'BOT' in result['prediction']:
    show_alert(result['confidence'])
    save_to_database(features, result)
```

### **Database Logging**
All detections are saved to `gamebot-detector/database.db`:
```sql
INSERT INTO gameplay (
    player_id, reaction_time, accuracy, 
    movement_speed, clicks_per_second, is_bot
) VALUES (?, ?, ?, ?, ?, ?)
```

## 🎛️ Game Controls

- **WASD**: Move player
- **Mouse**: Aim
- **Left Click**: Shoot
- **F1-F7**: Toggle cheats (for testing)
- **ESC**: Quit game

## 📊 Monitoring

### **In-Game Status**
- **Existing System**: Traditional anti-cheat status
- **ML Detector**: Connection and detection status
- **Real-time Stats**: Detection counts and rates

### **Console Logs**
- Detection results from both systems
- Feature values used for ML prediction
- Database save confirmations

### **Database Access**
Use your Flask app to view detection history:
```cmd
cd gamebot-detector
python app.py
# Visit http://localhost:5000
```

## 🐛 Troubleshooting

### **Common Issues**

**"ML integration not ready"**
```cmd
python setup_ml_integration.py
# Follow the setup instructions
```

**"No module named 'model'"**
```cmd
# Make sure gamebot-detector folder exists
# Check that model.py is in the folder
```

**"Model file not found"**
```cmd
cd gamebot-detector
python train_model.py
```

**"Database connection error"**
```cmd
cd gamebot-detector
python bot_simulator.py
```

## 🎯 Benefits

### **For Players**
- **Fair Gameplay**: Detects and alerts on cheating
- **Real-time Feedback**: Immediate detection results
- **Visual Alerts**: Clear in-game notifications

### **For Developers**
- **Dual Detection**: Two independent detection systems
- **Data Collection**: Comprehensive behavioral data
- **Research Ready**: Database for ML analysis
- **Extensible**: Easy to add new detection methods

### **For Research**
- **Real-world Data**: Actual gameplay patterns
- **Behavioral Analysis**: Player movement and accuracy
- **Detection Comparison**: Rule-based vs ML approaches
- **Performance Metrics**: Detection accuracy and speed

## 🚀 Next Steps

1. **Run the setup**: `python setup_ml_integration.py`
2. **Test the game**: `python game.py`
3. **Try cheats**: Press F1-F7 to test detection
4. **View results**: Check console and in-game UI
5. **Analyze data**: Use Flask app to view database

## 🎮 Enjoy Your ML-Powered Anti-Cheat Game! 🛡️🤖

---

*This integration combines the best of both worlds: traditional rule-based detection and modern machine learning for comprehensive anti-cheat protection.*
