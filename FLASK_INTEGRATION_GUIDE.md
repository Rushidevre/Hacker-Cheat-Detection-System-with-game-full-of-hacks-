# 🌐 Flask Integration Guide for Tank Game

Complete real-time connection between the tank game and Flask web dashboard.

## 🎯 What This Does

- **🌐 Live Dashboard**: Real-time data appears on Flask web interface
- **📊 Round Summary**: Complete round data displayed when game ends
- **🔄 Auto-Refresh**: Dashboard updates automatically with new data
- **🗄️ Database Sync**: All game data saved to gamebot-detector database
- **📈 Statistics**: Live stats and detection rates in web interface

## 🚀 Quick Setup

### Step 1: Start Flask Dashboard
```cmd
cd gamebot-detector
python app.py
```
**Keep this running!** Dashboard will be at: http://localhost:5000

### Step 2: Run Game with Flask Integration
```cmd
cd ..
python game.py
```

### Step 3: Monitor Dashboard
- **URL**: http://localhost:5000/dashboard
- **Login**: admin / admin
- **Watch**: Real-time game data appears live!

## 🎮 How It Works

### **Real-Time Data Flow:**
```
Tank Game → Flask Integration → Database → Web Dashboard → Browser
    ↓              ↓                ↓           ↓           ↓
Game Data → HTTP Requests → SQLite → Auto-Refresh → Live Display
```

### **Data Sent to Flask:**
1. **Every 2 seconds**: Player behavior data
2. **When cheats detected**: Immediate alert with details
3. **When round ends**: Complete summary with statistics
4. **All data**: Saved to database for web display

### **What You'll See:**

#### **In Game Console:**
```
🌐 Initializing Flask Integration...
✅ Successfully logged into Flask dashboard
🎯 Round 1 started! Duration: 30s
📊 Sent to Flask dashboard: BOT (Rule Based)
📊 Complete round data sent to Flask dashboard!
```

#### **In Game UI:**
```
🛡️ ANTI-CHEAT
✅ ACTIVE
Detections: X (High: Y)

🌐 FLASK DASHBOARD
✅ CONNECTED
Data sent: 15
```

#### **In Flask Dashboard:**
- **Live Statistics**: Total players, bots detected, humans
- **Recent Activity Table**: Shows Player_1 data in real-time
- **Auto-refresh**: Updates automatically every 30 seconds
- **Round Summary**: Complete statistics when round ends

## 📊 Dashboard Features

### **Live Statistics Cards:**
```
Total Players: 25
Bots Detected: 3
Human Players: 22
```

### **Recent Activity Table:**
| Player ID | Reaction Time | Accuracy | Speed | CPS | Status | Timestamp |
|-----------|---------------|----------|-------|-----|--------|-----------|
| Player_1  | 0.030s        | 75.0%    | 1200  | 5.0 | BOT    | 21:15:32  |
| Player_1  | 0.250s        | 75.0%    | 500   | 5.0 | HUMAN  | 21:15:30  |

### **Auto-Refresh:**
- **Every 30 seconds**: Dashboard updates automatically
- **Manual refresh**: Click refresh button for instant update
- **Real-time data**: Shows latest game activity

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
- **You should see**: Empty activity table initially

### **Step 3: Test Real-Time Updates**
In the game:
1. **Play normally** - Watch HUMAN entries appear
2. **Press F1** (Speed hack) - Watch BOT entries appear
3. **Press F2** (Aimbot) - Watch high accuracy BOT entries
4. **Press F6** (Rapid fire) - Watch high CPS BOT entries

### **Step 4: Test Round Completion**
- **Wait 30 seconds** - Round completes automatically
- **Check dashboard** - All round data displayed
- **See summary** - Complete statistics in console

## 🔧 Integration Details

### **Flask Integration Components:**

#### **`game_flask_integration.py`**
- **Flask Login**: Automatically logs into dashboard
- **Real-time Data**: Sends player data every 2 seconds
- **Round Summary**: Sends complete round data when game ends
- **Database Sync**: All data saved to gamebot-detector database

#### **Connection Methods:**
```python
# Login to Flask
session.post("http://localhost:5000/login", data={'username': 'admin', 'password': 'admin'})

# Send real-time data
insert_gameplay_record(player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot)

# Send round summary
send_round_summary_to_flask(round_summary)
```

#### **Data Flow:**
```python
# 1. Game detects cheat
if features['has_cheats']:
    result = {'prediction': 'BOT (Rule Based)', 'confidence': 0.98}

# 2. Send to Flask
send_to_flask_dashboard('Player_1', features, cheats_active, result)

# 3. Database updated
# 4. Browser shows new data
```

### **Feature Mapping for Flask:**
| Game Cheat | Flask Feature | Value Range | Dashboard Display |
|------------|---------------|-------------|------------------|
| Speed Hack | movement_speed | 900-1200 | High SPD |
| Aimbot | accuracy | 95-99% | High ACC |
| Rapid Fire | clicks_per_second | 10-15 | High CPS |
| Any Cheat | reaction_time | 0.05-0.08s | Low RT |

## 🎛️ Controls and Interface

### **Game Controls:**
- **WASD**: Move player
- **Mouse**: Aim
- **Left Click**: Shoot
- **F1-F7**: Toggle cheats
- **ESC**: Quit game

### **Flask Dashboard:**
- **Auto-refresh**: Every 30 seconds
- **Manual refresh**: Click refresh button
- **View history**: Scroll through detection table
- **Statistics**: Live counts and percentages

### **Status Indicators:**
```
🛡️ ANTI-CHEAT     ✅ ACTIVE/❌ NOT READY
🌐 FLASK DASHBOARD   ✅ CONNECTED/❌ NOT CONNECTED
```

## 📊 Real-Time Features

### **During Gameplay:**
- **Live Updates**: Data appears in dashboard every 2 seconds
- **Instant Detection**: Cheats appear immediately in web interface
- **Color Coding**: Red for bots, green for humans
- **Timestamps**: Exact time of each detection

### **When Round Ends:**
- **Complete Summary**: All round data sent to dashboard
- **Statistics Update**: Total counts updated
- **Database Ready**: All data available for analysis
- **Clean Display**: Organized table with all activity

### **Dashboard Auto-Refresh:**
- **30-second intervals**: Automatic updates
- **Manual option**: Force refresh anytime
- **Live indicators**: Shows current connection status
- **Error handling**: Graceful handling of connection issues

## 🐛 Troubleshooting

### **Common Issues:**

**"Flask app not running"**
```cmd
cd gamebot-detector
python app.py
# Keep this terminal open
```

**"Flask integration not ready"**
```cmd
# Check if Flask app is running
# Check if gamebot-detector folder exists
# Verify database is accessible
```

**"No data in dashboard"**
- Make sure game is running
- Check if Flask app is running on port 5000
- Verify cheats are activated (F1-F7)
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
- **Real-time Feedback**: Immediate cheat detection in web interface
- **Professional Interface**: Modern dashboard for monitoring
- **Historical Data**: Complete round history available
- **Visual Analytics**: Charts and statistics

### **For Admins:**
- **Live Monitoring**: Watch games in real-time browser
- **Database Access**: Full detection history
- **Professional Tools**: Web-based management interface
- **Easy Sharing**: Share dashboard URL with others

### **For Researchers:**
- **Real-world Data**: Live gameplay patterns
- **Visual Analytics**: Charts and graphs
- **Export Capabilities**: Download data for analysis
- **Professional Presentation**: Web-based results

## 🚀 Advanced Usage

### **Multiple Monitoring Options:**
```cmd
# Terminal 1: Flask Dashboard
cd gamebot-detector && python app.py

# Terminal 2: Game with Flask Integration
python game.py

# Terminal 3: Console Dashboard (optional)
python realtime_dashboard.py

# Browser: http://localhost:5000/dashboard
```

### **Custom Dashboard Views:**
- **Full Screen**: Open dashboard on separate monitor
- **Mobile Access**: Access dashboard from phone/tablet
- **Multiple Users**: Share dashboard URL with team
- **Presentation Mode**: Use dashboard for demonstrations

### **Data Analysis:**
```python
# Access database directly
import sqlite3
conn = sqlite3.connect('gamebot-detector/database.db')
# Analyze real-time detection patterns, cheat usage, etc.
```

## 🎮 Enjoy Your Flask-Connected Anti-Cheat Game! 🌐🎮🛡️

---

*This integration creates a professional web-based monitoring system that connects your tank game with a modern Flask dashboard, providing real-time cheat detection and comprehensive behavioral analytics accessible from any web browser.*
