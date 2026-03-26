# 🎮 Real-Time Gamebot Detector System

Complete real-time monitoring system with rounds, live dashboard, and instant cheat detection.

## 🎯 What This System Does

- **🕐 Timed Rounds**: 60-second game rounds with automatic restart
- **📊 Live Dashboard**: Real-time display of game activity and cheat detection
- **🤖 Instant Detection**: Immediate cheat detection and logging
- **🔄 Auto-Refresh**: Dashboard updates every 5 seconds
- **📈 Statistics**: Live stats and detection rates
- **🗄️ Database**: All data saved to gamebot-detector database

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

### Step 3: Start Flask Dashboard (Optional)
```cmd
cd gamebot-detector
python app.py
# Dashboard at: http://localhost:5000
```

### Step 4: Run Game with Real-Time System
```cmd
cd ..
python game.py
```

### Step 5: Monitor Real-Time Dashboard
```cmd
python realtime_dashboard.py
```

## 🎮 How It Works

### **Real-Time Data Flow:**
```
Tank Game → Round System → Database → Live Dashboard → Console
    ↓              ↓           ↓          ↓           ↓
Game Data → 60s Rounds → SQLite → Auto-Refresh → Statistics
```

### **Round System:**
1. **60-Second Rounds**: Game runs in timed rounds
2. **Auto-Restart**: New round starts automatically when time ends
3. **Round Summary**: Shows cheaters detected in each round
4. **Continuous Play**: Seamless transition between rounds

### **Detection Process:**
1. **Every 2 seconds**: Game checks player behavior
2. **Immediate Detection**: Cheats detected instantly
3. **Database Logging**: Results saved immediately
4. **Live Updates**: Dashboard shows new data in real-time

## 📊 What You'll See

### **In Game Console:**
```
🎯 Round 1 started! Duration: 60s
🔍 DEBUG - Cheat States: Speed=True, Aimbot=False, Rapid=False, Wall=False, NoRecoil=False, NoSpread=False, InfHealth=False
🚨 REAL-TIME DETECTION - Player Player_1
   Round: 1
   Cheats: speed_hack
   Method: Rule-based
   Confidence: 98.0%
   Features: RT=0.030s, ACC=75.0%
🏁 Round 1 completed!
   Cheaters detected: 1
   Starting new round...
🎯 Round 2 started! Duration: 60s
```

### **In Game UI:**
```
🛡️ ANTI-CHEAT
✅ ACTIVE
Detections: X (High: Y)

🎯 ROUND SYSTEM
✅ ROUND 2
Time: 45s
```

### **In Real-Time Dashboard:**
```
================================================================================
🎮 REAL-TIME GAMEBOT DETECTOR DASHBOARD
================================================================================
🕐 Last Updated: 2024-03-04 21:15:30

📊 STATISTICS:
   Total Records: 25
   Bot Detections: 3 (12.0%)
   Human Players: 22
   Recent Activity (60s): 8
   Recent Bots (60s): 2

🔍 RECENT ACTIVITY (Last 10 Records):
--------------------------------------------------------------------------------
PLAYER        | RT     | ACC    | SPD   | CPS   | TIME     | STATUS
--------------------------------------------------------------------------------
🔴 Player_1    | 0.030s | 75.0%  | 1200  | 5.0   | 21:15:25 🤖 BOT
🟢 Player_1    | 0.250s | 75.0%  | 500   | 5.0   | 21:15:20 👤 HUMAN
🔴 Player_1    | 0.050s | 99.0%  | 500   | 5.0   | 21:15:15 🤖 BOT
🟢 Player_1    | 0.250s | 75.0%  | 500   | 5.0   | 21:15:10 👤 HUMAN
```

## 🎯 Testing the System

### **Method 1: Game + Console**
1. **Run game**: `python game.py`
2. **Press F1-F7**: Activate cheats
3. **Watch console**: See real-time detection messages
4. **Watch rounds**: 60-second automatic rounds

### **Method 2: Game + Dashboard**
1. **Terminal 1**: `python game.py`
2. **Terminal 2**: `python realtime_dashboard.py`
3. **Activate cheats**: Press F1-F7 in game
4. **Watch dashboard**: Auto-refreshes every 5 seconds

### **Method 3: Full System**
1. **Terminal 1**: `cd gamebot-detector && python app.py`
2. **Terminal 2**: `python game.py`
3. **Terminal 3**: `python realtime_dashboard.py`
4. **Browser**: http://localhost:5000/dashboard
5. **Activate cheats**: Watch all three interfaces update!

## 🎛️ Round System Features

### **Automatic Round Management:**
- **Duration**: 60 seconds per round (configurable)
- **Auto-Restart**: New round starts immediately after previous ends
- **Round Summary**: Shows statistics for completed round
- **Continuous Play**: No manual intervention needed

### **Round Statistics:**
```python
{
    'round_number': 1,
    'duration': 60.0,
    'total_players': 1,
    'total_detections': 15,
    'cheater_count': 1,
    'cheaters': ['Player_1'],
    'cheat_statistics': {
        'speed_hack': 5,
        'aimbot': 3,
        'rapid_fire': 7
    },
    'detection_rate': 100.0
}
```

### **Real-Time Features:**
- **Instant Detection**: Cheats detected within 2 seconds
- **Live Logging**: Results saved to database immediately
- **Round Tracking**: Each detection tagged with round number
- **Cheat Breakdown**: Shows which cheats were used

## 📊 Dashboard Features

### **Live Statistics:**
- **Total Records**: All game data points
- **Bot Detections**: Total cheaters caught
- **Detection Rate**: Percentage of cheaters
- **Recent Activity**: Last 60 seconds of data
- **Recent Bots**: Cheats detected in last minute

### **Activity Table:**
- **Player ID**: Who was playing
- **Reaction Time**: How fast they responded
- **Accuracy**: Shooting precision
- **Movement Speed**: Player velocity
- **Clicks Per Second**: Input frequency
- **Timestamp**: When detected
- **Status**: BOT or HUMAN

### **Auto-Refresh:**
- **5 Second Intervals**: Dashboard updates automatically
- **Clear Screen**: Clean display each refresh
- **Color Coding**: Red for bots, green for humans
- **Time Stamps**: Shows when data was recorded

## 🔧 Customization

### **Change Round Duration:**
```python
# In game.py __init__
self.round_system_ready = init_round_system(120)  # 120 seconds
```

### **Change Dashboard Refresh Rate:**
```python
# In realtime_dashboard.py run()
time.sleep(3)  # Refresh every 3 seconds
```

### **Add More Players:**
```python
# Round system supports multiple players
add_real_time_player_data('Player_2', features, cheats)
add_real_time_player_data('Player_3', features, cheats)
```

## 🎯 Benefits

### **For Players:**
- **Fair Competition**: Cheaters detected immediately
- **Round Structure**: Clear start/end to gameplay
- **Instant Feedback**: Know when cheats are detected

### **For Admins:**
- **Real-Time Monitoring**: Watch games live
- **Automatic Detection**: No manual review needed
- **Comprehensive Data**: Complete detection history
- **Easy Setup**: Simple installation and use

### **For Researchers:**
- **Live Data Collection**: Real gameplay patterns
- **Behavioral Analysis**: How cheats affect gameplay
- **Detection Metrics**: System performance data
- **Database Access**: Full dataset for analysis

## 🐛 Troubleshooting

### **Common Issues:**

**"Round system not ready"**
```cmd
# Check gamebot-detector setup
cd gamebot-detector
python train_model.py
```

**"No data in dashboard"**
```cmd
# Make sure game is running and cheats are active
python game.py
# Press F1-F7 to generate data
```

**"Database connection error"**
```cmd
# Check database exists
cd gamebot-detector
dir database.db
```

**"Flask app not running"**
```cmd
# Optional - Flask app not required for real-time system
cd gamebot-detector
python app.py
```

### **Debug Steps:**
1. **Check game console**: Look for round start messages
2. **Check dashboard**: Should show live data
3. **Activate cheats**: Press F1-F7 to test detection
4. **Check database**: Data should be saved immediately

## 🚀 Advanced Usage

### **Multiple Monitoring Interfaces:**
```cmd
# Terminal 1: Game
python game.py

# Terminal 2: Console Dashboard
python realtime_dashboard.py

# Terminal 3: Flask Web Dashboard
cd gamebot-detector && python app.py

# Browser: http://localhost:5000/dashboard
```

### **Data Analysis:**
```python
# Access database directly
import sqlite3
conn = sqlite3.connect('gamebot-detector/database.db')
# Analyze detection patterns, cheat usage, etc.
```

### **Custom Alerts:**
```python
# Add custom detection rules
if features['reaction_time'] < 0.02:
    # Super-human reaction - alert admin
    send_alert("Super-human reaction detected!")
```

## 🎮 Enjoy Your Real-Time Anti-Cheat System! 🎯🤖📊

---

*This system provides complete real-time monitoring of your tank game with automatic round management, instant cheat detection, and live dashboard updates. Perfect for fair gameplay and comprehensive anti-cheat analysis.*
