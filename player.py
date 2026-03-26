import pygame
import math
import time
import random
from typing import List, Tuple, Optional, Any

class Player:
    """
    Simple player class for ML security research game
    Includes detectable cheat behaviors for analysis
    """
    
    def __init__(self, x: float, y: float, color: Tuple[int, int, int], player_id: int):
        # Position and movement
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.angle = 0
        self.color = color
        self.player_id = player_id
        self.radius = 15
        
        # Movement settings
        self.normal_speed = 8.0  # Much faster for responsive gameplay
        self.current_speed = self.normal_speed
        self.is_human = False  # Track if this is human-controlled
        
        # AI behavior settings
        self.aggression_level = random.uniform(0.5, 1.0)  # How aggressive bot is
        self.preferred_distance = random.uniform(100, 200)  # Preferred combat distance
        self.reaction_time = random.uniform(0.1, 0.3)  # Reaction time in seconds
        self.last_action_time = 0
        self.movement_pattern = random.choice(['aggressive', 'defensive', 'flanker'])  # Bot personality
        
        # Health and combat
        self.max_health = 100
        self.health = self.max_health
        self.is_alive = True
        self.respawn_timer = 0
        self.respawn_time = 3.0
        
        # Statistics
        self.kills = 0
        self.deaths = 0
        
        self.shots_hit = 0
        self.time_alive = 0
        self.spawn_time = time.time()
        
        # Cheat flags (for ML detection)
        self.speed_hack = False
        self.aimbot = False
        self.wallhack = False
        self.no_recoil = False
        self.no_spread = False
        self.rapid_fire = False
        self.infinite_health = False  # New infinite health hack
        
        # Cheat multipliers
        self.speed_multiplier = 2.5
        self.fire_rate_multiplier = 0.1
        
        # Movement tracking for ML analysis
        self.last_position = (x, y)
        self.position_history = []
        self.speed_history = []
        
        print(f"[CHEAT_DETECTION] Player {player_id} initialized at position ({x}, {y})")
    
    def update(self, dt: float, keys, mouse_pos: Tuple[int, int], other_players: List[Any]):
        """Update player state"""
        if not self.is_alive:
            self.respawn_timer += dt
            if self.respawn_timer >= self.respawn_time:
                self.respawn()
            return
        
        # Update time alive
        self.time_alive += dt
        
        # Handle movement based on control type
        if self.is_human:
            self.handle_human_movement(keys, dt)
            self.handle_aiming(mouse_pos)
        else:
            self.handle_ai_movement(dt, other_players)
        
        # Track movement for ML analysis
        self.track_movement(dt)
        
        # Apply cheat effects
        self.apply_cheat_effects(other_players)
    
    def handle_human_movement(self, keys, dt: float):
        """Handle WASD movement for human player with improved responsiveness"""
        # Calculate movement vector
        dx = dy = 0
        
        if keys[pygame.K_w]:
            dy = -1
        if keys[pygame.K_s]:
            dy = 1
        if keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_d]:
            dx = 1
        
        # Normalize diagonal movement
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707
        
        # Apply speed (may be modified by cheats)
        self.vx = dx * self.current_speed
        self.vy = dy * self.current_speed
        
        # Update position immediately for responsiveness
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Keep player in bounds
        self.x = max(self.radius, min(800 - self.radius, self.x))
        self.y = max(self.radius, min(600 - self.radius, self.y))
    
    def handle_ai_movement(self, dt: float, other_players: List[Any]):
        """Advanced AI movement with specific behavior patterns"""
        current_time = time.time()
        
        # Find targets and analyze situation
        enemies = [p for p in other_players if p != self and p.is_alive]
        if not enemies:
            # No enemies - patrol behavior
            self.patrol_behavior(dt)
            return
        
        # Find nearest enemy
        nearest_enemy = min(enemies, key=lambda p: math.sqrt((p.x - self.x)**2 + (p.y - self.y)**2))
        distance_to_enemy = math.sqrt((nearest_enemy.x - self.x)**2 + (nearest_enemy.y - self.y)**2)
        
        # Apply movement pattern based on bot personality
        if self.movement_pattern == 'aggressive':
            self.aggressive_movement(dt, nearest_enemy, distance_to_enemy, current_time)
        elif self.movement_pattern == 'defensive':
            self.defensive_movement(dt, nearest_enemy, distance_to_enemy, current_time)
        elif self.movement_pattern == 'flanker':
            self.flanker_movement(dt, nearest_enemy, distance_to_enemy, current_time, other_players)
        
        # Always aim at nearest enemy
        self.angle = math.atan2(nearest_enemy.y - self.y, nearest_enemy.x - self.x)
    
    def aggressive_movement(self, dt: float, target, distance: float, current_time: float):
        """Aggressive bot - rushes enemies"""
        speed_multiplier = 1.2 if self.aggression_level > 0.7 else 1.0
        
        if distance > self.preferred_distance:
            # Move towards target quickly
            dx = target.x - self.x
            dy = target.y - self.y
            length = math.sqrt(dx**2 + dy**2)
            if length > 0:
                dx /= length
                dy /= length
                self.vx = dx * self.current_speed * speed_multiplier
                self.vy = dy * self.current_speed * speed_multiplier
        else:
            # Circle around target at close range
            tangent_x = -(target.y - self.y) / distance
            tangent_y = (target.x - self.x) / distance
            self.vx = tangent_x * self.current_speed * 0.8
            self.vy = tangent_y * self.current_speed * 0.8
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.keep_in_bounds()
    
    def defensive_movement(self, dt: float, target, distance: float, current_time: float):
        """Defensive bot - maintains optimal distance"""
        optimal_distance = self.preferred_distance * 1.5
        
        if distance < optimal_distance * 0.7:
            # Too close - back away
            dx = self.x - target.x
            dy = self.y - target.y
        elif distance > optimal_distance * 1.3:
            # Too far - approach cautiously
            dx = target.x - self.x
            dy = target.y - self.y
        else:
            # Good distance - strafe
            dx = -(target.y - self.y) / distance
            dy = (target.x - self.x) / distance
        
        length = math.sqrt(dx**2 + dy**2)
        if length > 0:
            dx /= length
            dy /= length
            self.vx = dx * self.current_speed * 0.9
            self.vy = dy * self.current_speed * 0.9
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.keep_in_bounds()
    
    def flanker_movement(self, dt: float, target, distance: float, current_time: float, other_players: list):
        """Flanker bot - tries to attack from sides"""
        # Calculate flank position
        flank_angle = math.atan2(target.y - self.y, target.x - self.x)
        flank_angle += math.pi / 2  # 90 degrees to the side
        
        flank_distance = 150
        flank_x = target.x + math.cos(flank_angle) * flank_distance
        flank_y = target.y + math.sin(flank_angle) * flank_distance
        
        # Move to flank position
        dx = flank_x - self.x
        dy = flank_y - self.y
        length = math.sqrt(dx**2 + dy**2)
        
        if length > 20:  # Not at flank position yet
            dx /= length
            dy /= length
            speed = self.current_speed * 1.1  # Slightly faster when flanking
            self.vx = dx * speed
            self.vy = dy * speed
        else:
            # At flank position - circle around target
            tangent_x = -(target.y - self.y) / distance
            tangent_y = (target.x - self.x) / distance
            self.vx = tangent_x * self.current_speed * 0.7
            self.vy = tangent_y * self.current_speed * 0.7
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.keep_in_bounds()
    
    def patrol_behavior(self, dt: float):
        """Patrol behavior when no enemies"""
        if random.random() < 0.02:  # 2% chance to change direction
            self.vx = random.uniform(-1, 1) * self.current_speed * 0.6
            self.vy = random.uniform(-1, 1) * self.current_speed * 0.6
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.keep_in_bounds()
    
    def keep_in_bounds(self):
        """Keep player in bounds with bounce"""
        if self.x <= self.radius or self.x >= 800 - self.radius:
            self.vx = -self.vx * 0.8
            self.x = max(self.radius, min(800 - self.radius, self.x))
        if self.y <= self.radius or self.y >= 600 - self.radius:
            self.vy = -self.vy * 0.8
            self.y = max(self.radius, min(600 - self.radius, self.y))
    
    def handle_aiming(self, mouse_pos: Tuple[int, int]):
        """Handle mouse aiming"""
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.atan2(dy, dx)
    
    def track_movement(self, dt: float):
        """Track movement patterns for ML analysis"""
        current_pos = (self.x, self.y)
        
        # Calculate speed
        if self.last_position:
            distance = math.sqrt((current_pos[0] - self.last_position[0])**2 + 
                               (current_pos[1] - self.last_position[1])**2)
            speed = distance / dt if dt > 0 else 0
            self.speed_history.append(speed)
            
            # Keep only recent history
            if len(self.speed_history) > 60:  # 1 second at 60 FPS
                self.speed_history.pop(0)
        
        self.position_history.append(current_pos)
        if len(self.position_history) > 180:  # 3 seconds
            self.position_history.pop(0)
        
        self.last_position = current_pos
    
    def apply_cheat_effects(self, other_players: List['Player']):
        """Apply active cheat effects"""
        # Speed hack
        if self.speed_hack:
            self.current_speed = self.normal_speed * self.speed_multiplier
            if len(self.speed_history) > 0 and self.speed_history[-1] > self.normal_speed * 1.8:
                print(f"[CHEAT_DETECTION] Speed hack detected - Player {self.player_id} speed: {self.speed_history[-1]:.2f}")
        else:
            self.current_speed = self.normal_speed
        
        # Aimbot effect (handled in weapon.py)
        # Wallhack effect (handled in rendering)
    
    def take_damage(self, damage: int, attacker: Optional[Any]):
        """Apply damage to player with infinite health hack"""
        if not self.is_alive:
            return
        
        # Apply infinite health hack
        if self.infinite_health:
            print(f"[CHEAT_DETECTION] Infinite health hack detected - Player {self.player_id} took {damage} damage but health unchanged")
            return  # Don't apply damage
        
        self.health -= damage
        print(f"[ML_DATA] Player {self.player_id} took {damage} damage from Player {attacker.player_id if attacker else 'Unknown'}, health: {self.health}/{self.max_health}")
        
        if self.health <= 0:
            self.die(attacker)
    
    def die(self, killer: Optional[Any]):
        """Handle player death"""
        self.is_alive = False
        self.deaths += 1
        self.respawn_timer = 0
        
        # Log death data for ML analysis
        death_data = f"DEATH_DATA:Victim={self.player_id},Killer={killer.player_id if killer else 'Unknown'},TimeAlive={self.time_alive:.2f},TotalDeaths={self.deaths},Cheats={self.get_cheat_status()}"
        print(f"[ML_DATA] {death_data}")
        
        # Update killer stats
        if killer:
            killer.kills += 1
            kill_data = f"KILL_DATA:Killer={killer.player_id},Victim={self.player_id},TotalKills={killer.kills},Cheats={killer.get_cheat_status()}"
            print(f"[ML_DATA] {kill_data}")
        
        print(f"Player {self.player_id} died. Respawning in {self.respawn_time} seconds...")
    
    def respawn(self):
        """Respawn player"""
        self.is_alive = True
        self.health = self.max_health
        self.time_alive = 0
        self.spawn_time = time.time()
        
        # Random spawn position
        self.x = 100 + (self.player_id % 2) * 600
        self.y = 100 + (self.player_id // 2) * 400
        
        # Log respawn
        respawn_data = f"RESPAWN_DATA:Player={self.player_id},Position=({self.x:.0f},{self.y:.0f}),TotalDeaths={self.deaths},Cheats={self.get_cheat_status()}"
        print(f"[ML_DATA] {respawn_data}")
        
        print(f"Player {self.player_id} respawned")
    
    def toggle_cheat(self, cheat_name: str):
        """Toggle a specific cheat"""
        if cheat_name == "speed":
            self.speed_hack = not self.speed_hack
            print(f"[CHEAT_DETECTION] Speed hack {'ENABLED' if self.speed_hack else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "aimbot":
            self.aimbot = not self.aimbot
            print(f"[CHEAT_DETECTION] Aimbot {'ENABLED' if self.aimbot else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "wallhack":
            self.wallhack = not self.wallhack
            print(f"[CHEAT_DETECTION] Wallhack {'ENABLED' if self.wallhack else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "norecoil":
            self.no_recoil = not self.no_recoil
            print(f"[CHEAT_DETECTION] No recoil {'ENABLED' if self.no_recoil else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "nospread":
            self.no_spread = not self.no_spread
            print(f"[CHEAT_DETECTION] No spread {'ENABLED' if self.no_spread else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "rapidfire":
            self.rapid_fire = not self.rapid_fire
            print(f"[CHEAT_DETECTION] Rapid fire {'ENABLED' if self.rapid_fire else 'DISABLED'} for Player {self.player_id}")
        
        elif cheat_name == "infinite_health":
            self.infinite_health = not self.infinite_health
            print(f"[CHEAT_DETECTION] Infinite health {'ENABLED' if self.infinite_health else 'DISABLED'} for Player {self.player_id}")
        
        else:
            print(f"[CHEAT_DETECTION] Unknown cheat: {cheat_name}")
    
    def get_cheat_status(self) -> str:
        """Get all active cheat states for ML analysis"""
        return f"SpeedHack:{self.speed_hack},Aimbot:{self.aimbot},Wallhack:{self.wallhack},NoRecoil:{self.no_recoil},NoSpread:{self.no_spread},RapidFire:{self.rapid_fire},InfiniteHealth:{self.infinite_health}"
    
    def has_active_cheats(self) -> bool:
        """Check if any cheats are currently active"""
        return any([self.speed_hack, self.aimbot, self.wallhack, self.no_recoil, self.no_spread, self.rapid_fire, self.infinite_health])
    
    def get_average_speed(self) -> float:
        """Get average movement speed for ML analysis"""
        if len(self.speed_history) == 0:
            return 0
        return sum(self.speed_history) / len(self.speed_history)
    
    def get_kdr(self) -> float:
        """Calculate kill/death ratio"""
        if self.deaths == 0:
            return self.kills
        return self.kills / self.deaths
    
    def get_stats(self) -> str:
        """Get player statistics for ML analysis"""
        return f"Player={self.player_id},Kills={self.kills},Deaths={self.deaths},KDR={self.get_kdr():.2f},TimeAlive={self.time_alive:.2f},AvgSpeed={self.get_average_speed():.2f},Cheats={self.get_cheat_status()}"
    
    def draw_on_surface(self, surface: pygame.Surface):
        """Draw player on specific surface"""
        if not self.is_alive:
            return
        
        # Draw player circle with gradient effect
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        
        # Draw inner circle for depth
        inner_color = tuple(min(255, c + 50) for c in self.color)
        pygame.draw.circle(surface, inner_color, (int(self.x), int(self.y)), self.radius - 3)
        
        # Draw health bar with background
        bar_width = 50
        bar_height = 8
        bar_x = self.x - bar_width // 2
        bar_y = self.y - self.radius - 20
        
        # Background
        pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(surface, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Health with gradient
        health_width = int(bar_width * (self.health / self.max_health))
        if self.health > 50:
            health_color = (0, 255, 0)
        elif self.health > 25:
            health_color = (255, 255, 0)
        else:
            health_color = (255, 0, 0)
        
        pygame.draw.rect(surface, health_color, (bar_x + 2, bar_y + 2, health_width - 4, bar_height - 4))
        
        # Draw aiming direction with thicker line
        aim_length = 35
        aim_x = self.x + math.cos(self.angle) * aim_length
        aim_y = self.y + math.sin(self.angle) * aim_length
        pygame.draw.line(surface, (255, 255, 255), (self.x, self.y), (aim_x, aim_y), 3)
        
        # Draw player ID with background
        font = pygame.font.Font(None, 18)
        text = font.render(f"P{self.player_id}", True, (255, 255, 255))
        text_rect = text.get_rect(center=(self.x, self.y))
        pygame.draw.rect(surface, (0, 0, 0), text_rect.inflate(6, 2))
        surface.blit(text, text_rect)
