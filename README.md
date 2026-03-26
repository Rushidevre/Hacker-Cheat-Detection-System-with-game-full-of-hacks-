# Python Multiplayer Shooting Game for ML Security Research

A simple, standalone multiplayer shooting game built with Python and Pygame, designed specifically for testing and training ML-based cheat detection systems.

## Purpose

This game is created **exclusively for educational and security research purposes**. It provides a controlled environment for:
- Training ML models to detect cheating behaviors
- Analyzing player movement patterns and shooting accuracy  
- Testing anti-cheat detection algorithms
- Collecting labeled data for supervised learning

## Features

### Core Gameplay
- **2-4 Players**: Local multiplayer on same screen
- **Simple Arena**: 800x600 playing field with obstacles
- **Top-down View**: Easy for ML analysis of movement patterns
- **Health System**: Damage, death, and respawn mechanics
- **Score Tracking**: Kills, deaths, and K/D ratio

### Detectable Cheats (For Testing Only)
All cheats are implemented as toggleable features with debug keys:

**Player 1 Controls (WASD + Mouse):**
- **F1**: Speed Hack (2.5x movement speed)
- **F2**: Aimbot (auto-aim at nearest enemy)
- **F3**: Wallhack (see enemies through walls)
- **F4**: No Recoil (perfect accuracy)
- **F5**: No Spread (bullets always go straight)
- **F6**: Rapid Fire (10x fire rate)

**Player 2 Controls (Arrow Keys):**
- **1-6**: Same cheats as above (number keys)

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Setup
1. Clone or download the project files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Run the Game
```bash
python game.py
```

## Project Structure

```
├── game.py              # Main game loop and rendering
├── player.py            # Player class with movement and cheats
├── weapon.py            # Weapon system with shooting mechanics
├── data_collector.py    # ML data collection and export
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Game Controls

### Player 1 (Red)
- **Movement**: W/A/S/D keys
- **Aim**: Mouse movement
- **Shoot**: Left mouse button
- **Cheats**: F1-F6 keys

### Player 2 (Blue) - AI Controlled
- **Movement**: Arrow keys (if human controlled)
- **Cheats**: 1-6 number keys

### Global Controls
- **P**: Pause/Resume game
- **R**: Restart game
- **L**: Toggle data logging
- **S**: Print current statistics
- **ESC**: Exit game

## ML Data Collection

### Automatic Data Logging
The game automatically collects comprehensive data for ML training:

```python
[ML_DATA] TIMESTAMP=123.45,PLAYER=1,HEALTH=75,POSITION_X=400,POSITION_Y=300,KILLS=2,DEATHS=1,SPEED=7.5,CHEATS=SpeedHack:true,Aimbot:false
```

### Data Features Collected
- **Position & Movement**: X/Y coordinates, velocity, angle
- **Combat Stats**: Health, kills, deaths, accuracy
- **Cheat Flags**: All active cheat states
- **Movement Patterns**: Speed variance, movement analysis
- **Temporal Data**: Time alive, session duration

### Data Export
Use the data_collector.py module to export training data:

```python
from data_collector import DataCollector

collector = DataCollector()
collector.export_session_data("training_data")
```

This generates:
- `training_data.json` - Raw session data
- `training_data.csv` - Flattened data for ML training

## ML Training Data Format

### CSV Features
```csv
timestamp,player_id,pos_x,pos_y,vel_x,vel_y,health,kills,deaths,kdr,average_speed,speed_hack,aimbot,wallhack,movement_pattern,label
```

### JSON Structure
```json
{
  "timestamp": 1234567890.123,
  "game_time": 45.67,
  "players": [
    {
      "player_id": 1,
      "position": {"x": 400, "y": 300},
      "health": 75,
      "cheats": {
        "speed_hack": true,
        "aimbot": false
      },
      "movement_stats": {
        "movement_pattern": "linear_pattern",
        "speed_variance": 2.34
      }
    }
  ]
}
```

## Usage for ML Training

### 1. Data Collection
Run games with various cheat combinations:
```bash
# Normal gameplay (label: 0)
python game.py

# With cheats enabled (label: 1)
# Press F1-F6 during gameplay to enable cheats
```

### 2. Feature Engineering
Extract relevant features from collected data:
- Movement velocity statistics
- Aim angle changes over time
- Shot accuracy patterns
- Movement pattern classification
- Performance metrics (KDR, accuracy)

### 3. Model Training
```python
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# Load training data
df = pd.read_csv('training_data.csv')

# Prepare features and labels
features = ['average_speed', 'kdr', 'accuracy', 'speed_variance', 'movement_pattern']
X = df[features]
y = df['label']

# Train model
model = RandomForestClassifier(n_estimators=100)
model.fit(X, y)
```

## Detection Algorithms

### Movement Analysis
- **Speed Anomalies**: Detect sudden speed changes
- **Pattern Recognition**: Identify unnatural movement patterns
- **Teleportation Detection**: Spot impossible position changes

### Aim Analysis  
- **Snap-to-Target**: Detect instant aim changes
- **Accuracy Analysis**: Identify superhuman accuracy
- **Tracking Patterns**: Analyze aim smoothness

### Behavioral Analysis
- **Performance Metrics**: Abnormal K/D ratios
- **Reaction Times**: Superhuman response times
- **Consistency**: Inhuman performance consistency

## Security Research Applications

### Detection Algorithm Testing
- Test various ML algorithms (Random Forest, SVM, Neural Networks)
- Compare detection accuracy vs false positive rates
- Optimize for real-time performance

### Behavioral Analysis
- Study how cheaters adapt their behavior
- Identify subtle cheating patterns  
- Develop robust detection heuristics

### Anti-Cheat Development
- Validate detection algorithms
- Test evasion techniques
- Improve response systems

## Advanced Features

### Movement Pattern Analysis
The system automatically classifies movement patterns:
- **Linear Pattern**: Straight-line movement
- **Circular Pattern**: Circular/strafing movement
- **High Speed**: Abnormally fast movement
- **Stationary**: No movement
- **Normal**: Regular player movement

### Statistical Analysis
- Speed variance calculation
- Accuracy tracking
- K/D ratio monitoring
- Time-based performance analysis

### Real-time Detection
The game provides real-time cheat detection logging:
```
[CHEAT_DETECTION] Speed hack detected - Player 1 speed: 7.50
[CHEAT_DETECTION] Aimbot cheat detected - Player 1
[CHEAT_DETECTION] Wallhack ENABLED for Player 1
```

## Ethical Guidelines

⚠️ **Educational Purpose Only**: This game is designed for security research and ML training. Do not use these techniques in actual online games.

🔒 **Ethical Usage**: 
- Use only for authorized security testing
- Do not distribute cheat tools
- Follow responsible disclosure practices

📊 **Data Privacy**: All collected data is local and for research purposes only.

## Technical Requirements

- **Python**: 3.7 or higher
- **Pygame**: 2.5.2 or higher
- **OS**: Windows, macOS, or Linux
- **Memory**: Minimal requirements
- **Processor**: Any modern CPU

## Troubleshooting

### Common Issues
1. **Import Error**: Install requirements with `pip install -r requirements.txt`
2. **No Display**: Ensure you have a graphical environment
3. **Lag**: Reduce data collection interval in game.py
4. **Cheats Not Working**: Check key bindings and player focus

### Performance Tips
- Reduce data collection frequency for better performance
- Lower FPS limit if experiencing lag
- Close other applications while collecting data

## Contributing

This is a research project. Contributions should focus on:
- Improving detection accuracy
- Adding new cheat types for testing
- Enhancing data collection
- Optimizing performance

## License

Educational/Research Use Only. Not for commercial distribution or malicious use.

---

**Note**: This game simulates cheating behaviors for research purposes only. The implemented "cheats" are designed to be detectable and serve as training data for ML security systems.
"# Hacker-Cheat-Detection-System-with-game-full-of-hacks-" 
