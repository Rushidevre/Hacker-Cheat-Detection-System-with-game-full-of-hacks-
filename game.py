import pygame
import sys
import time
import math
import os
from typing import List, Tuple, Any, Dict
from player import Player
from weapon import Weapon, Bullet
from data_collector_standalone import GameDataCollector
from anti_cheat_system import GameAntiCheatSystem
from game_simple_ml import init_simple_ml, detect_with_simple_ml, update_simple_ml_shot_data, get_simple_ml_summary
from game_round_system import init_round_system, start_new_round, end_current_round, add_real_time_player_data, get_real_time_dashboard_stats
from game_flask_integration import init_flask_integration, send_to_flask_dashboard, send_round_summary_to_flask, get_flask_connection_status

class Game:
    """
    Main game class for ML security research
    Handles game loop, rendering, and data collection
    """
    
    def __init__(self):
        pygame.init()
        
        # Screen settings - Single split screen
        self.width = 1200  # 800 + 400 for UI
        self.height = 600
        self.game_width = 800
        self.ui_width = 400
        
        # Single screen that will be split
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("ML Security Research - Game & UI")
        
        # Game settings
        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False
        self.game_time = 0
        self.max_players = 4
        
        # Players
        self.players: List[Player] = []
        self.weapons: List[Weapon] = []
        self.bullets: List[Bullet] = []
        
        # Data collection
        self.data_logging = True
        self.data_collection_interval = 1.0
        self.last_data_collection = 0
        
        # Anti-Cheat System Integration
        self.data_collector = GameDataCollector()
        self.anti_cheat = GameAntiCheatSystem()
        self.human_player_collector = None
        self.last_cheat_check = 0
        self.cheat_detection_interval = 2.0  # Check every 2 seconds
        
        # Simple ML Integration
        self.simple_ml_ready = init_simple_ml()
        
        # Round System Integration
        self.round_system_ready = init_round_system(30)  # 30 second rounds
        self.current_round_info = None
        self.round_start_time = 0
        self.round_completed = False
        
        # Flask Integration
        self.flask_integration_ready = init_flask_integration()
        
        # Anti-cheat UI
        self.cheat_alert = None
        self.cheat_alert_timer = 0
        self.cheat_alert_duration = 3.0  # Show alert for 3 seconds
        
        # Colors
        self.bg_color = (30, 30, 40)  # Darker game background
        self.wall_color = (100, 100, 120)
        self.ui_bg_color = (20, 20, 30)  # Dark UI background
        
        # Obstacles (simple walls)
        self.obstacles = [
            pygame.Rect(200, 150, 100, 20),
            pygame.Rect(500, 150, 100, 20),
            pygame.Rect(350, 250, 100, 20),
            pygame.Rect(200, 350, 100, 20),
            pygame.Rect(500, 350, 100, 20),
            pygame.Rect(350, 450, 100, 20),
        ]
        
        # Initialize players
        self.init_players()
        
        print("[ML_DATA_COLLECTION] Game initialized for cheat detection research")
        print("Split Screen: Game (Left 800px) | UI (Right 400px)")
        self.log_game_start()
    
    def init_players(self):
        """Initialize all players - Player 1 is human, others are AI bots"""
        colors = [
            (255, 100, 100),  # Red (Human)
            (100, 100, 255),  # Blue (Bot)
            (100, 255, 100),  # Green (Bot)
            (255, 255, 100),  # Yellow (Bot)
        ]
        
        spawn_positions = [
            (100, 100),
            (700, 100),
            (100, 500),
            (700, 500),
        ]
        
        for i in range(self.max_players):
            player = Player(
                spawn_positions[i][0],
                spawn_positions[i][1],
                colors[i],
                i + 1
            )
            
            # Set Player 1 as human-controlled, others as AI bots
            player.is_human = (i == 0)
            
            # Initialize anti-cheat data collection for human player
            if player.is_human:
                self.human_player_collector = self.data_collector.add_player(1)
                print(f"[ANTI_CHEAT] Added human player to monitoring system")
            
            weapon = Weapon(player)
            
            self.players.append(player)
            self.weapons.append(weapon)
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # Global controls
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.restart_game()
                elif event.key == pygame.K_l:
                    self.data_logging = not self.data_logging
                    print(f"[ML_DATA_COLLECTION] {'ENABLED' if self.data_logging else 'DISABLED'}")
                elif event.key == pygame.K_s:
                    self.print_current_stats()
                
                # Player 1 cheats (F1-F6) - ONLY HUMAN PLAYER
                elif event.key == pygame.K_F1:
                    self.players[0].toggle_cheat("speed")
                    # Update cheat simulation in data collector
                    if self.human_player_collector:
                        self.human_player_collector.set_increased_speed_mode(self.players[0].speed_hack)
                elif event.key == pygame.K_F2:
                    self.players[0].toggle_cheat("aimbot")
                    # Update cheat simulation in data collector
                    if self.human_player_collector:
                        self.human_player_collector.set_perfect_aim_mode(self.players[0].aimbot)
                elif event.key == pygame.K_F3:
                    self.players[0].toggle_cheat("wallhack")
                elif event.key == pygame.K_F4:
                    self.players[0].toggle_cheat("norecoil")
                elif event.key == pygame.K_F5:
                    self.players[0].toggle_cheat("nospread")
                elif event.key == pygame.K_F6:
                    self.players[0].toggle_cheat("rapidfire")
                elif event.key == pygame.K_F7:
                    self.players[0].toggle_cheat("infinite_health")
    
    def update(self, dt: float):
        """Update game state with improved responsiveness and fixed input"""
        if self.paused:
            return
        
        self.game_time += dt
        
        # Get input states
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]
        
        # Update players with strict input separation
        for i, player in enumerate(self.players):
            # Update weapon cheats
            self.weapons[i].update_cheats()
            
            # CRITICAL FIX: Only human player gets keyboard/mouse input
            if player.is_human:
                # Human player gets full input
                player.update(dt, keys, mouse_pos, self.players)
                
                # Update anti-cheat data collection
                if self.human_player_collector:
                    # Find nearest enemy for tracking
                    nearest_enemy = self.find_nearest_enemy(player)
                    
                    # Update player position tracking
                    self.data_collector.update_player_position(1, player.x, player.y)
                
                # Handle shooting for human player
                if mouse_pressed:
                    bullet = self.weapons[i].shoot(time.time(), mouse_pos, self.players)
                    if bullet:
                        self.bullets.append(bullet)
                        
                        # Log shot to anti-cheat system
                        if self.human_player_collector:
                            # Check if shot will hit (simplified)
                            hit = self.will_shot_hit(bullet, self.players)
                            nearest_enemy = self.find_nearest_enemy(player)
                            enemy_pos = (nearest_enemy.x, nearest_enemy.y) if nearest_enemy else None
                            self.data_collector.log_shot(1, hit, enemy_pos)
                        
                        # Update simple ML shot statistics
                        if self.simple_ml_ready:
                            update_simple_ml_shot_data(hit)
            else:
                # AI players get NO input - completely autonomous
                player.update(dt, None, None, self.players)
                
                # AI shooting with improved rates
                if player.is_alive:
                    shoot_chance = 0.08  # 8% chance per frame (much higher)
                    
                    # Aggressive bots shoot more
                    if player.movement_pattern == 'aggressive':
                        shoot_chance = 0.12
                    
                    if random.random() < shoot_chance:
                        nearest_enemy = self.find_nearest_enemy(player)
                        if nearest_enemy:
                            ai_mouse_pos = (int(nearest_enemy.x), int(nearest_enemy.y))
                            bullet = self.weapons[i].shoot(time.time(), ai_mouse_pos, self.players)
                            if bullet:
                                self.bullets.append(bullet)
        
        # Update bullets
        self.bullets = [bullet for bullet in self.bullets if bullet.update(dt)]
        
        # Check collisions
        self.check_collisions()
        
        # Collect ML data
        if self.data_logging and self.game_time - self.last_data_collection >= self.data_collection_interval:
            self.collect_ml_data()
            self.last_data_collection = self.game_time
        
        # Anti-Cheat Detection Check
        if self.game_time - self.last_cheat_check >= self.cheat_detection_interval:
            self.check_for_cheats()
            self.last_cheat_check = self.game_time
        
        # Update cheat alert timer
        if self.cheat_alert_timer > 0:
            self.cheat_alert_timer -= dt
            if self.cheat_alert_timer <= 0:
                self.cheat_alert = None
    
    def find_nearest_enemy(self, player: Player) -> Player:
        """Find nearest enemy for AI"""
        nearest = None
        shortest_distance = float('inf')
        
        for other in self.players:
            if other == player or not other.is_alive:
                continue
            
            distance = math.sqrt((other.x - player.x)**2 + (other.y - player.y)**2)
            if distance < shortest_distance:
                shortest_distance = distance
                nearest = other
        
        return nearest
    
    def will_shot_hit(self, bullet: Bullet, players: List[Player]) -> bool:
        """Simplified hit prediction for anti-cheat logging"""
        if not bullet:
            return False
        
        # Simple distance-based prediction
        for player in players:
            if player.player_id == bullet.owner_id or not player.is_alive:
                continue
            
            distance = math.sqrt((player.x - bullet.x)**2 + (player.y - bullet.y)**2)
            if distance < 30:  # Hit threshold
                return True
        
        return False
    
    def check_for_cheats(self):
        """Check for cheating behavior using both existing and simple ML systems"""
        # Check human player (Player 1)
        human_player = self.players[0] if self.players else None
        if not human_player or not human_player.is_human:
            return
        
        # Existing anti-cheat system check
        if self.anti_cheat.is_ready():
            result = self.anti_cheat.check_player(1)
            
            if result['detected']:
                confidence = result['confidence']
                print(f"🛡️ EXISTING SYSTEM: CHEAT DETECTED! Confidence: {confidence:.3f}")
                self.show_cheat_alert(confidence)
        
        # NEW: Simple ML Integration
        if self.simple_ml_ready:
            human_weapon = self.weapons[0] if self.weapons else None
            
            ml_result = detect_with_simple_ml(human_player, human_weapon, self.game_time)
            
            if ml_result.get('detected', False):
                prediction = ml_result.get('prediction', 'UNKNOWN')
                confidence = ml_result.get('confidence', 0.0)
                method = ml_result.get('method', 'Unknown')
                
                print(f"🤖 SIMPLE ML: {prediction} (Confidence: {confidence:.1%}, Method: {method})")
                
                # Show alert for ML detection
                self.show_cheat_alert(confidence)
        
        # Update simple ML shot statistics
        if self.simple_ml_ready:
            update_simple_ml_shot_data(False)  # Will be updated when shots are fired
    
    def send_real_time_data(self):
        """Send real-time player data to round system and Flask dashboard"""
        if not self.round_system_ready:
            return
        
        # Get human player (Player 1)
        human_player = self.players[0] if self.players else None
        if not human_player or not human_player.is_human:
            return
        
        # Get player features (reuse from simple ML integration)
        try:
            from game_simple_ml import simple_ml_integration
            if simple_ml_integration:
                features = simple_ml_integration.extract_game_features(human_player, None, self.game_time)
                
                # Get cheat states
                cheats_active = {
                    'speed_hack': getattr(human_player, 'speed_hack', False),
                    'aimbot': getattr(human_player, 'aimbot', False),
                    'rapid_fire': getattr(human_player, 'rapid_fire', False),
                    'wallhack': getattr(human_player, 'wallhack', False),
                    'no_recoil': getattr(human_player, 'no_recoil', False),
                    'no_spread': getattr(human_player, 'no_spread', False),
                    'infinite_health': getattr(human_player, 'infinite_health', False)
                }
                
                # Get detection result
                detection_result = {
                    'prediction': 'HUMAN',
                    'confidence': 0.5,
                    'method': 'Rule-based'
                }
                
                if features.get('has_cheats', False):
                    detection_result = {
                        'prediction': 'BOT (Rule Based)',
                        'confidence': 0.98,
                        'method': 'Rule-based'
                    }
                
                # Send to round system
                add_real_time_player_data('Player_1', features, cheats_active)
                
                # Send to Flask dashboard
                if self.flask_integration_ready:
                    send_to_flask_dashboard('Player_1', features, cheats_active, detection_result)
                
        except Exception as e:
            print(f"❌ Error sending real-time data: {e}")
    
    def show_cheat_alert(self, confidence: float):
        """Display cheat alert in game UI"""
        self.cheat_alert = {
            'confidence': confidence,
            'time': self.game_time
        }
        self.cheat_alert_timer = self.cheat_alert_duration
        
        # Determine alert level
        if confidence > 0.95:
            alert_level = "HIGH"
            color = (255, 50, 50)  # Red
        else:
            alert_level = "MEDIUM"
            color = (255, 200, 50)  # Orange
        
        print(f"[ANTI_CHEAT] {alert_level} CONFIDENCE DETECTION: {confidence:.1%}")
    
    def draw_cheat_alert(self, surface: pygame.Surface):
        """Draw cheat alert on screen"""
        if not self.cheat_alert:
            return
        
        # Alert text
        confidence = self.cheat_alert['confidence']
        alert_text = f"⚠️ SUSPICIOUS ACTIVITY DETECTED ({confidence:.1%})"
        
        # Determine color based on confidence
        if confidence > 0.95:
            color = (255, 50, 50)  # Red for high confidence
        else:
            color = (255, 200, 50)  # Orange for medium confidence
        
        # Create text surface
        font = pygame.font.Font(None, 36)
        text_surface = font.render(alert_text, True, color)
        text_rect = text_surface.get_rect(center=(self.game_width // 2, 50))
        
        # Draw background
        bg_rect = text_rect.inflate(20, 10)
        pygame.draw.rect(surface, (40, 40, 40), bg_rect)
        pygame.draw.rect(surface, color, bg_rect, 2)
        
        # Draw text
        surface.blit(text_surface, text_rect)
    
    def check_collisions(self):
        """Check bullet collisions with players and obstacles"""
        for bullet in self.bullets[:]:
            # Check obstacle collisions
            bullet_rect = pygame.Rect(bullet.x - 3, bullet.y - 3, 6, 6)
            for obstacle in self.obstacles:
                if bullet_rect.colliderect(obstacle):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    break
            
            # Check player collisions
            for player in self.players:
                if not player.is_alive or player.player_id == bullet.owner_id:
                    continue
                
                distance = math.sqrt((player.x - bullet.x)**2 + (player.y - bullet.y)**2)
                if distance < player.radius:
                    # Hit!
                    player.take_damage(bullet.damage, self.get_player_by_id(bullet.owner_id))
                    
                    # Register hit for accuracy tracking
                    for weapon in self.weapons:
                        if weapon.owner.player_id == bullet.owner_id:
                            weapon.register_hit()
                            break
                    
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    break
    
    def get_player_by_id(self, player_id: int) -> Player:
        """Get player by ID"""
        for player in self.players:
            if player.player_id == player_id:
                return player
        return None
    
    def collect_ml_data(self):
        """Collect data for ML analysis"""
        for player in self.players:
            data_point = self.generate_data_point(player)
            print(f"[ML_DATA] {data_point}")
    
    def generate_data_point(self, player: Player) -> str:
        """Generate comprehensive data point for ML analysis"""
        data = f"TIMESTAMP={self.game_time:.2f}"
        data += f",PLAYER={player.player_id}"
        data += f",HEALTH={player.health}"
        data += f",POSITION_X={player.x:.1f}"
        data += f",POSITION_Y={player.y:.1f}"
        data += f",ANGLE={player.angle:.3f}"
        data += f",KILLS={player.kills}"
        data += f",DEATHS={player.deaths}"
        data += f",TIME_ALIVE={player.time_alive:.2f}"
        data += f",KDR={player.get_kdr():.2f}"
        data += f",SPEED={player.get_average_speed():.2f}"
        data += f",CHEATS={player.get_cheat_status()}"
        
        # Add weapon stats
        weapon = self.weapons[player.player_id - 1]
        data += f",WEAPON_CHEATS={weapon.get_cheat_status()}"
        data += f",ACCURACY={weapon.get_accuracy():.1f}"
        data += f",SHOTS_FIRED={weapon.shots_fired}"
        
        # Add game context
        data += f",GAME_TIME={self.game_time:.2f}"
        data += f",PLAYERS_ACTIVE={self.count_active_players()}"
        
        return data
    
    def count_active_players(self) -> int:
        """Count active (alive) players"""
        return sum(1 for player in self.players if player.is_alive)
    
    def render(self):
        """Render game and UI on split screen"""
        # Clear entire screen
        self.screen.fill(self.bg_color)
        
        # Draw dividing line between game and UI
        pygame.draw.line(self.screen, (100, 100, 100), (self.game_width, 0), (self.game_width, self.height), 3)
        
        # === GAME AREA (Left 800px) ===
        # Create game surface
        game_surface = pygame.Surface((self.game_width, self.height))
        game_surface.fill(self.bg_color)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            pygame.draw.rect(game_surface, self.wall_color, obstacle)
        
        # Draw wallhack effects
        self.draw_wallhack_effects_on_surface(game_surface)
        
        # Draw cheat alert
        self.draw_cheat_alert(game_surface)
        
        # Draw players
        for player in self.players:
            player.draw_on_surface(game_surface)
        
        # Draw weapons
        for weapon in self.weapons:
            weapon.draw_on_surface(game_surface)
        
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw_on_surface(game_surface)
        
        # Blit game area to main screen
        self.screen.blit(game_surface, (0, 0))
        
        # === UI AREA (Right 400px) ===
        ui_surface = pygame.Surface((self.ui_width, self.height))
        ui_surface.fill(self.ui_bg_color)
        self.draw_ui_on_surface(ui_surface)
        
        # Blit UI area to main screen
        self.screen.blit(ui_surface, (self.game_width, 0))
        
        # Update display
        pygame.display.flip()
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
    
    def draw_wallhack_effects_on_surface(self, surface: pygame.Surface):
        """Draw wallhack effects on specific surface"""
        for player in self.players:
            if player.wallhack and player.is_alive:
                for other in self.players:
                    if other == player or not other.is_alive:
                        continue
                    
                    # Check if other player is behind obstacle
                    if self.is_player_behind_wall(player, other):
                        # Draw outline through walls
                        pygame.draw.circle(surface, (255, 0, 0), 
                                         (int(other.x), int(other.y)), 
                                         other.radius + 5, 2)
                        
                        # Draw line to show wallhack usage
                        pygame.draw.line(surface, (255, 0, 0), 
                                       (player.x, player.y), 
                                       (other.x, other.y), 1)
    
    def is_player_behind_wall(self, viewer: Player, target: Player) -> bool:
        """Check if target is behind a wall from viewer's perspective"""
        # Simple line-of-sight check
        steps = 20
        for i in range(steps):
            t = i / steps
            check_x = viewer.x + (target.x - viewer.x) * t
            check_y = viewer.y + (target.y - viewer.y) * t
            
            for obstacle in self.obstacles:
                if obstacle.collidepoint(check_x, check_y):
                    return True
        
        return False
    
    def draw_ui_on_surface(self, surface: pygame.Surface):
        """Draw clean, organized UI on specific surface"""
        # Fonts
        font_small = pygame.font.Font(None, 16)
        font_medium = pygame.font.Font(None, 20)
        font_large = pygame.font.Font(None, 24)
        
        # Title
        title = font_large.render("🎮 GAME STATUS", True, (255, 255, 255))
        surface.blit(title, (20, 10))
        
        # Game Info
        info_text = f"Time: {self.game_time:.1f}s  |  Players: {self.count_active_players()}/{self.max_players}"
        info_surface = font_medium.render(info_text, True, (200, 200, 255))
        surface.blit(info_surface, (20, 45))
        
        # Player Stats - Clean List
        y_offset = 80
        for i, player in enumerate(self.players):
            if player.is_human:
                status = "YOU"
                color = (255, 100, 100) if player.is_alive else (150, 50, 50)
            else:
                status = f"BOT ({player.movement_pattern[:3].upper()})"
                color = player.color if player.is_alive else (100, 100, 100)
            
            stats = f"P{player.player_id} {status}: K:{player.kills} D:{player.deaths} HP:{player.health}"
            if player.has_active_cheats():
                stats += " [CHEATS]"
            
            text_surface = font_small.render(stats, True, color)
            surface.blit(text_surface, (20, y_offset + i * 22))
        
        # Active Cheats - Clean List
        y_offset = 180
        human_player = self.players[0]
        
        cheats_title = font_medium.render("🎯 ACTIVE CHEATS", True, (255, 255, 100))
        surface.blit(cheats_title, (20, y_offset))
        
        cheats = [
            ("F1", "Speed", human_player.speed_hack),
            ("F2", "Aimbot", human_player.aimbot),
            ("F3", "Wallhack", human_player.wallhack),
            ("F4", "No Recoil", human_player.no_recoil),
            ("F5", "No Spread", human_player.no_spread),
            ("F6", "Rapid Fire", human_player.rapid_fire),
            ("F7", "Infinite Health", human_player.infinite_health)
        ]
        
        for i, (key, name, active) in enumerate(cheats):
            status = "ON" if active else "OFF"
            status_color = (0, 255, 0) if active else (255, 100, 100)
            
            cheat_text = font_small.render(f"{key}: {name}", True, (255, 255, 255))
            status_surface = font_small.render(status, True, status_color)
            
            surface.blit(cheat_text, (20, y_offset + 30 + i * 22))
            surface.blit(status_surface, (180, y_offset + 30 + i * 22))
        
        # Anti-Cheat Status
        y_offset = 370
        anti_cheat_title = font_medium.render("🛡️ ANTI-CHEAT", True, (255, 255, 100))
        surface.blit(anti_cheat_title, (20, y_offset))
        
        # Check anti-cheat system status
        if self.anti_cheat.is_ready():
            status_text = "✅ ACTIVE"
            status_color = (0, 255, 0)
            
            # Get detection statistics
            stats = self.anti_cheat.get_statistics()
            stats_text = f"Detections: {stats['total_detections']} (High: {stats['high_confidence']})"
        else:
            status_text = "❌ NOT READY"
            status_color = (255, 100, 100)
            stats_text = "Train models first"
        
        status_surface = font_small.render(status_text, True, status_color)
        surface.blit(status_surface, (20, y_offset + 30))
        
        stats_surface = font_small.render(stats_text, True, (200, 200, 255))
        surface.blit(stats_surface, (20, y_offset + 50))
        
        # NEW: Flask Dashboard Status
        y_offset += 80
        flask_title = font_medium.render("� FLASK DASHBOARD", True, (255, 255, 100))
        surface.blit(flask_title, (20, y_offset))
        
        if self.flask_integration_ready:
            try:
                flask_status = get_flask_connection_status()
                if flask_status.get('flask_connected', False):
                    flask_status_text = "✅ CONNECTED"
                    flask_status_color = (0, 255, 0)
                    flask_stats_text = f"Data sent: {flask_status.get('total_round_data', 0)}"
                else:
                    flask_status_text = "❌ NOT CONNECTED"
                    flask_status_color = (255, 100, 100)
                    flask_stats_text = "Start Flask app"
            except:
                flask_status_text = "❌ ERROR"
                flask_status_color = (255, 100, 100)
                flask_stats_text = "Check connection"
        else:
            flask_status_text = "❌ NOT READY"
            flask_status_color = (255, 100, 100)
            flask_stats_text = "Check gamebot-detector"
        
        flask_status_surface = font_small.render(flask_status_text, True, flask_status_color)
        surface.blit(flask_status_surface, (20, y_offset + 30))
        
        flask_stats_surface = font_small.render(flask_stats_text, True, (200, 200, 255))
        surface.blit(flask_stats_surface, (20, y_offset + 50))
        
        # Controls
        y_offset = 460
        controls_title = font_medium.render("🎮 CONTROLS", True, (255, 255, 100))
        surface.blit(controls_title, (20, y_offset))
        
        controls = [
            "WASD + Mouse: Move & Aim",
            "Left Click: Shoot",
            "F1-F7: Toggle Cheats",
            "P: Pause | R: Restart | S: Stats"
        ]
        
        for i, control in enumerate(controls):
            text_surface = font_small.render(f"• {control}", True, (200, 200, 255))
            surface.blit(text_surface, (20, y_offset + 30 + i * 20))
        
        # Paused indicator
        if self.paused:
            pause_surface = font_large.render("⏸ PAUSED", True, (255, 255, 0))
            text_rect = pause_surface.get_rect(center=(self.ui_width // 2, self.height // 2))
            
            # Background
            bg_rect = text_rect.inflate(40, 20)
            pygame.draw.rect(surface, (40, 40, 40), bg_rect)
            
            surface.blit(pause_surface, text_rect)
    
    def print_current_stats(self):
        """Print current game statistics"""
        print("=== CURRENT GAME STATS ===")
        print(f"Game Time: {self.game_time:.1f}s")
        print(f"Active Players: {self.count_active_players()}/{self.max_players}")
        
        for player in self.players:
            print(f"- {player.get_stats()}")
        
        for i, weapon in enumerate(self.weapons):
            print(f"  Weapon P{i+1}: Accuracy {weapon.get_accuracy():.1f}% ({weapon.shots_hit}/{weapon.shots_fired})")
        
        print("========================")
    
    def restart_game(self):
        """Restart the game"""
        print("Restarting game...")
        
        # Reset players
        for player in self.players:
            player.health = player.max_health
            player.is_alive = True
            player.kills = 0
            player.deaths = 0
            player.time_alive = 0
            player.shots_fired = 0
            player.shots_hit = 0
            
            # Reset position
            spawn_positions = [(100, 100), (700, 100), (100, 500), (700, 500)]
            player.x = spawn_positions[player.player_id - 1][0]
            player.y = spawn_positions[player.player_id - 1][1]
        
        # Reset weapons
        for weapon in self.weapons:
            weapon.shots_fired = 0
            weapon.shots_hit = 0
        
        # Clear bullets
        self.bullets.clear()
        
        # Reset game time
        self.game_time = 0
        
        print("Game restarted!")
        self.log_game_start()
    
    def log_game_start(self):
        """Log game start for ML analysis"""
        log_data = f"GAME_START:Time={time.time():.2f},Players={self.max_players},Map=TestArena"
        print(f"[ML_GAME] {log_data}")
    
    def run(self):
        """Main game loop with split screen setup and round system"""
        print("Starting game with split screen...")
        print("Screen Layout: Game (Left 800px) | UI (Right 400px)")
        print("Press ESC to quit")
        
        # Start first round
        if self.round_system_ready:
            self.current_round_info = start_new_round()
            self.round_start_time = time.time()
            print(f"🎯 Round {self.current_round_info['round_number']} started! Duration: 30s")
        
        while self.running:
            # Calculate delta time for smooth movement
            dt = self.clock.tick(60) / 1000.0  # 60 FPS, convert to seconds
            
            # Check round status
            if self.round_system_ready and not self.round_completed:
                from game_round_system import round_system
                if not round_system.is_round_active():
                    # Round ended - show summary and end game
                    summary = end_current_round()
                    if summary:  # Check if summary is not None
                        print(f"🏁 Round {summary['round_number']} completed!")
                        print(f"   Duration: {summary['duration']:.1f} seconds")
                        print(f"   Total detections: {summary['total_detections']}")
                        print(f"   Cheaters detected: {summary['cheater_count']}")
                        print(f"   GAME OVER - Round completed!")
                        
                        # Send complete round summary to Flask dashboard
                        if self.flask_integration_ready:
                            send_round_summary_to_flask(summary)
                            print(f"📊 Complete round data sent to Flask dashboard!")
                    else:
                        print("🏁 Round completed but no summary available")
                    
                    self.round_completed = True
                    self.running = False  # End the game after round completes
            
            # Handle events first for immediate input response
            self.handle_events()
            
            # Update game state
            self.update(dt)
            
            # Check for cheats and send real-time data
            self.check_for_cheats()
            self.send_real_time_data()
            
            # Render everything
            self.render()
        
        # End current round if game ends
        if self.round_system_ready:
            end_current_round()
            print("🎮 Game Ended - Round system stopped")
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    import random  # Import here to avoid circular imports
    game = Game()
    game.run()
