# 🌐 Web Integration Guide for Tank Game

Real-time connection between the tank game and your Flask web dashboard.

## 🎯 What This Does

- **Live Dashboard**: Game data appears in real-time on Flask web dashboard
- **Database Sync**: All detections saved to gamebot-detector database
- **Dual Detection**: Game + Web dashboard both show cheat detection
- **Real-time Updates**: Browser updates automatically with new detections
- **Professional Interface**: Modern dark-themed dashboard for monitoring

## 🚀 Quick Setup

### Step 1: Install Dependencies
```cmd
pip install flask numpy pandas scikit-learn joblib requests
```

### Step 2: Setup ML System
```cmd
cd gamebot-detector
python bot_simulator.py    # Generate training data
python train_model.py      # Train ML model
```

### Step 3: Start Flask Dashboard
```cmd
cd gamebot-detector
python app.py
```
**Keep this running!** Dashboard will be at: http://localhost:5000

### Step 4: Setup Web Integration
```cmd
cd ..
python setup_web_integration.py
```

### Step 5: Run Game
```cmd
python game.py
```

## 🎮 How It Works

### **Real-time Data Flow:**
```
Tank Game → Web Integration → Flask Dashboard → Browser
    ↓              ↓                ↓              ↓
Game Data → Feature Extraction → Database → Live Updates
```

### **Detection Process:**
1. **Game detects cheats** every 2 seconds
2. **Features extracted** (reaction time, accuracy, speed, CPS)
3. **Data sent to Flask** via web integration
4. **Database updated** with detection results
5. **Browser refreshes** showing new data

### **What You'll See:**

#### **In Game Console:**
```
🛡️ EXISTING SYSTEM: CHEAT DETECTED! Confidence: 0.892
🌐 WEB DASHBOARD: BOT (Rule Based) (Confidence: 95.0%, Method: Rule-based)
📊 Sent to Flask dashboard: BOT (Rule Based)
```

#### **In Game UI:**
```
🛡️ ANTI-CHEAT
✅ ACTIVE
Detections: 3 (High: 1)

🌐 WEB DASHBOARD
✅ CONNECTED
Web Detections: 2/5
```

#### **In Browser Dashboard:**
- **Live Statistics**: Total players, bots detected, humans
- **Recent Activity Table**: Shows Player_1 detections in real-time
- **Auto-refresh**: Updates every 30 seconds
- **Professional UI**: Dark theme with modern design

## 🎯 Testing the System

### **Step 1: Start Both Systems**
```cmd
# Terminal 1: Start Flask dashboard
cd gamebot-detector
python app.py

# Terminal 2: Run game
python game.py
```

### **Step 2: Open Dashboard**
- **URL**: http://localhost:5000/dashboard
- **Login**: admin / admin
- **You should see**: Recent activity table with game data

### **Step 3: Test Cheats**
In the game, press these keys:
- **F1** (Speed hack) → Immediate detection in console + dashboard
- **F2** (Aimbot) → Detection with high accuracy
- **F6** (Rapid fire) → Detection with high CPS

### **Step 4: Watch Real-time Updates**
- **Game Console**: Shows detection messages
- **Game UI**: Shows web connection status
- **Browser Dashboard**: Auto-refreshes with new detections

## 📊 Dashboard Features

### **Statistics Cards:**
```
Total Players: 15
Bots Detected: 3
Human Players: 12
```

### **Recent Activity Table:**
| Player ID | Reaction Time | Accuracy | Speed | CPS | Status | Timestamp |
|-----------|---------------|----------|-------|-----|--------|-----------|
| Player_1  | 0.050s        | 98.0%    | 1100  | 5.0 | BOT    | 08:45:32  |

### **Quick Actions:**
- **Test Detection**: Manual testing interface
- **Refresh Data**: Force refresh dashboard
- **Export Data**: Download detection history

## 🔧 Integration Details

### **Web Integration Components:**

#### **`game_web_integration.py`**
- **Flask Login**: Automatically logs into dashboard
- **Feature Extraction**: Converts game data to ML format
- **Real-time Updates**: Sends data to Flask every 2 seconds
- **Database Sync**: Saves results to gamebot-detector database

#### **Connection Methods:**
```python
# Login to Flask
session.post("http://localhost:5000/login", data={'username': 'admin', 'password': 'admin'})

# Send detection data
insert_gameplay_record(player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot)
```

#### **Data Flow:**
```python
# 1. Game detects cheat
if features['has_cheats']:
    result = {'prediction': 'BOT (Rule Based)', 'confidence': 0.95}

# 2. Send to Flask
send_to_flask_dashboard('Player_1', features, result)

# 3. Database updated
# 4. Browser shows new data
```

### **Feature Mapping for Web:**
| Game Cheat | ML Feature | Value Range | Detection |
|------------|------------|-------------|------------|
| Speed Hack | movement_speed | 800-1100 | Rule-based |
| Aimbot | accuracy | 95-98% | Rule-based |
| Rapid Fire | clicks_per_second | 8-14 | Rule-based |
| Any Cheat | reaction_time | 0.05-0.08s | Rule-based |

## 🎛️ Controls and Interface

### **Game Controls:**
- **WASD**: Move player
- **Mouse**: Aim
- **Left Click**: Shoot
- **F1-F7**: Toggle cheats
- **ESC**: Quit game

### **Web Dashboard:**
- **Auto-refresh**: Every 30 seconds
- **Manual refresh**: Click refresh button
- **Test detection**: Use testing interface
- **View history**: Scroll through detection table

### **Status Indicators:**
```
🛡️ ANTI-CHEAT     ✅ ACTIVE/❌ NOT READY
🌐 WEB DASHBOARD   ✅ CONNECTED/❌ NOT CONNECTED
```

## 🐛 Troubleshooting

### **Common Issues:**

**"Flask app not running"**
```cmd
cd gamebot-detector
python app.py
# Keep this terminal open
```

**"Web integration not ready"**
```cmd
python setup_web_integration.py
# Follow the setup instructions
```

**"No data in dashboard"**
- Make sure game is running
- Check if cheats are activated (F1-F7)
- Verify Flask app is running on port 5000
- Check browser console for errors

**"Connection refused"**
- Start Flask app first: `python app.py`
- Check if port 5000 is available
- Try restarting both applications

**"Login failed"**
- Default credentials: admin / admin
- Check Flask app is running
- Verify login endpoint is accessible

### **Debug Steps:**
1. **Check Flask**: Visit http://localhost:5000/login
2. **Check Game**: Look for "✅ Successfully logged into Flask dashboard"
3. **Check Data**: Activate cheats and watch console
4. **Check Browser**: Refresh dashboard manually

## 🎯 Benefits

### **For Players:**
- **Real-time Feedback**: Immediate cheat detection
- **Visual Dashboard**: Professional monitoring interface
- **Historical Data**: Track detection patterns over time

### **For Developers:**
- **Live Monitoring**: Watch detection in real-time
- **Database Access**: Full detection history
- **Professional Interface**: Modern web dashboard
- **Easy Testing**: Built-in detection testing tools

### **For Research:**
- **Data Collection**: Comprehensive behavioral database
- **Real-world Testing**: Actual gameplay patterns
- **Visual Analytics**: Charts and statistics
- **Export Capabilities**: Download data for analysis

## 🚀 Advanced Usage

### **Custom Detection Thresholds:**
Edit `game_web_integration.py` to adjust sensitivity:
```python
# Make detection more sensitive
if features['has_cheats']:
    confidence = 0.99  # Higher confidence
```

### **Multiple Players:**
The system can be extended to monitor multiple players:
```python
# Track Player_1, Player_2, etc.
for player_id in ['Player_1', 'Player_2']:
    detect_and_send_to_web(player, weapon, game_time)
```

### **Custom Dashboard:**
Modify Flask templates in `gamebot-detector/templates/` for custom UI.

## 🎮 Enjoy Your Web-Connected Anti-Cheat Game! 🌐🎮🛡️

---

*This integration creates a professional monitoring system that connects your tank game with a modern web dashboard, providing real-time cheat detection and comprehensive behavioral analytics.*
