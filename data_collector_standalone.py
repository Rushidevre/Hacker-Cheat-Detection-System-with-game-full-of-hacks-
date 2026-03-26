"""
Standalone Data Collection Module for Behavioral Anomaly-Based Anti-Cheat System
Collects player behavior data without pygame dependency for testing
"""

import time
import csv
import math
import os
from typing import List, Dict, Any, Optional
from collections import deque


class DataCollector:
    """
    Collects and logs player behavior data for ML-based cheat detection
    Tracks movement, shooting patterns, accuracy, and reaction times
    """
    
    def __init__(self, player_id: int = 1):
        self.player_id = player_id
        self.csv_file = "game_behavior.csv"
        
        # Initialize CSV file with headers
        self._initialize_csv()
        
        # Tracking variables
        self.last_shot_time = 0
        self.enemy_appearance_time = {}
        self.shots_fired = 0
        self.shots_hit = 0
        self.last_position = (0, 0)
        self.last_velocity = (0, 0)
        self.position_history = deque(maxlen=10)  # Track last 10 positions
        self.velocity_history = deque(maxlen=10)  # Track last 10 velocities
        
        # Performance tracking
        self.last_log_time = 0
        self.log_interval = 0.1  # Log every 100ms to avoid performance impact
        
        # Cheat simulation flags
        self.perfect_aim_mode = False
        self.zero_reaction_mode = False
        self.increased_speed_mode = False
        
        print(f"[DATA_COLLECTOR] Initialized for Player {player_id}")
        print(f"[DATA_COLLECTOR] Logging to: {self.csv_file}")
    
    def _initialize_csv(self):
        """Initialize CSV file with headers if it doesn't exist"""
        file_exists = os.path.exists(self.csv_file)
        
        with open(self.csv_file, 'a', newline='') as file:
            writer = csv.writer(file)
            
            if not file_exists:
                headers = [
                    'timestamp', 'player_id', 'player_x', 'player_y', 
                    'enemy_x', 'enemy_y', 'player_velocity', 'distance_to_enemy',
                    'reaction_time', 'shots_fired', 'shots_hit', 'accuracy_percentage',
                    'time_between_shots', 'enemy_visible_flag', 'label'
                ]
                writer.writerow(headers)
    
    def update_position(self, x: float, y: float):
        """Update player position and calculate velocity"""
        current_time = time.time()
        
        # Calculate velocity
        if self.last_position != (0, 0):
            dt = current_time - self.last_log_time if self.last_log_time > 0 else 0.016
            if dt > 0:
                vx = (x - self.last_position[0]) / dt
                vy = (y - self.last_position[1]) / dt
                velocity = math.sqrt(vx**2 + vy**2)
                
                self.velocity_history.append(velocity)
                self.last_velocity = (vx, vy)
        
        self.position_history.append((x, y))
        self.last_position = (x, y)
    
    def log_shot(self, hit: bool, enemy_pos: Optional[tuple] = None):
        """Log shooting behavior"""
        current_time = time.time()
        
        self.shots_fired += 1
        if hit:
            self.shots_hit += 1
        
        # Calculate time between shots
        time_between_shots = current_time - self.last_shot_time if self.last_shot_time > 0 else 0
        self.last_shot_time = current_time
        
        # Calculate reaction time
        reaction_time = self._calculate_reaction_time(enemy_pos)
        
        # Get current position and velocity
        player_x, player_y = self.last_position
        player_velocity = self.velocity_history[-1] if self.velocity_history else 0
        
        # Calculate distance to enemy
        distance_to_enemy = 0
        enemy_x, enemy_y = 0, 0
        if enemy_pos:
            enemy_x, enemy_y = enemy_pos
            distance_to_enemy = math.sqrt((player_x - enemy_x)**2 + (player_y - enemy_y)**2)
        
        # Check if enemy is visible (simplified - assume visible if within reasonable distance)
        enemy_visible = 1 if distance_to_enemy < 500 and distance_to_enemy > 0 else 0
        
        # Calculate accuracy
        accuracy = (self.shots_hit / self.shots_fired * 100) if self.shots_fired > 0 else 0
        
        # Determine label based on cheat simulation
        label = self._get_label()
        
        # Log data point
        self._log_data_point(
            player_x, player_y, enemy_x, enemy_y, player_velocity,
            distance_to_enemy, reaction_time, time_between_shots, enemy_visible, label, accuracy
        )
    
    def _calculate_reaction_time(self, enemy_pos: Optional[tuple]) -> float:
        """Calculate reaction time to enemy appearance"""
        if not enemy_pos:
            return 0
        
        current_time = time.time()
        enemy_key = f"{int(enemy_pos[0])}_{int(enemy_pos[1])}"
        
        if enemy_key in self.enemy_appearance_time:
            reaction_time = current_time - self.enemy_appearance_time[enemy_key]
            
            # Apply zero reaction time cheat if enabled
            if self.zero_reaction_mode:
                reaction_time = 0.001  # Near-zero reaction time
            
            return reaction_time
        else:
            # First time seeing this enemy
            self.enemy_appearance_time[enemy_key] = current_time
            return 0.001  # Minimal reaction time for first encounter
    
    def _get_label(self) -> int:
        """Get data label based on active cheat simulation"""
        if any([self.perfect_aim_mode, self.zero_reaction_mode, self.increased_speed_mode]):
            return 1  # Cheat
        return 0  # Normal
    
    def _log_data_point(self, player_x: float, player_y: float, enemy_x: float, enemy_y: float,
                      player_velocity: float, distance_to_enemy: float, reaction_time: float,
                      time_between_shots: float, enemy_visible: int, label: int, accuracy: float):
        """Log a single data point to CSV"""
        current_time = time.time()
        
        with open(self.csv_file, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                f"{current_time:.3f}", self.player_id, f"{player_x:.2f}", f"{player_y:.2f}",
                f"{enemy_x:.2f}", f"{enemy_y:.2f}", f"{player_velocity:.2f}",
                f"{distance_to_enemy:.2f}", f"{reaction_time:.3f}", self.shots_fired,
                self.shots_hit, f"{accuracy:.2f}", f"{time_between_shots:.3f}",
                enemy_visible, label
            ])
    
    def set_perfect_aim_mode(self, enabled: bool):
        """Enable/disable perfect aim simulation"""
        self.perfect_aim_mode = enabled
        print(f"[DATA_COLLECTOR] Perfect aim mode: {'ENABLED' if enabled else 'DISABLED'}")
    
    def set_zero_reaction_mode(self, enabled: bool):
        """Enable/disable zero reaction time simulation"""
        self.zero_reaction_mode = enabled
        print(f"[DATA_COLLECTOR] Zero reaction mode: {'ENABLED' if enabled else 'DISABLED'}")
    
    def set_increased_speed_mode(self, enabled: bool):
        """Enable/disable increased speed simulation"""
        self.increased_speed_mode = enabled
        print(f"[DATA_COLLECTOR] Increased speed mode: {'ENABLED' if enabled else 'DISABLED'}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current collection statistics"""
        accuracy = (self.shots_hit / self.shots_fired * 100) if self.shots_fired > 0 else 0
        avg_velocity = sum(self.velocity_history) / len(self.velocity_history) if self.velocity_history else 0
        
        return {
            'shots_fired': self.shots_fired,
            'shots_hit': self.shots_hit,
            'accuracy': accuracy,
            'avg_velocity': avg_velocity,
            'data_points': len(self.position_history)
        }
    
    def reset_session(self):
        """Reset session-specific data"""
        self.shots_fired = 0
        self.shots_hit = 0
        self.last_shot_time = 0
        self.enemy_appearance_time.clear()
        self.position_history.clear()
        self.velocity_history.clear()
        print(f"[DATA_COLLECTOR] Session reset for Player {self.player_id}")


# Integration helper for game
class GameDataCollector:
    """
    Helper class to integrate data collection with the main game
    Provides clean interface for game to log data without performance impact
    """
    
    def __init__(self):
        self.collectors = {}
        self.last_update_time = 0
        self.update_interval = 0.05  # Update every 50ms for smooth tracking
    
    def add_player(self, player_id: int) -> DataCollector:
        """Add a new player to track"""
        collector = DataCollector(player_id)
        self.collectors[player_id] = collector
        return collector
    
    def update_player_position(self, player_id: int, x: float, y: float):
        """Update player position with performance optimization"""
        current_time = time.time()
        
        # Only update at specified interval to avoid performance impact
        if current_time - self.last_update_time >= self.update_interval:
            if player_id in self.collectors:
                self.collectors[player_id].update_position(x, y)
            self.last_update_time = current_time
    
    def log_shot(self, player_id: int, hit: bool, enemy_pos: Optional[tuple] = None):
        """Log a shot from a player"""
        if player_id in self.collectors:
            self.collectors[player_id].log_shot(hit, enemy_pos)
    
    def get_collector(self, player_id: int) -> Optional[DataCollector]:
        """Get data collector for specific player"""
        return self.collectors.get(player_id)
    
    def get_all_statistics(self) -> Dict[int, Dict[str, Any]]:
        """Get statistics for all tracked players"""
        return {pid: collector.get_statistics() for pid, collector in self.collectors.items()}
