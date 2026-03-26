import pygame
import math
import random
from typing import List, Optional, Tuple

class Bullet:
    """Simple bullet class for projectile tracking"""
    
    def __init__(self, x: float, y: float, angle: float, speed: float, damage: int, owner_id: int):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.owner_id = owner_id
        self.lifetime = 2.0
        self.age = 0
    
    def update(self, dt: float) -> bool:
        """Update bullet position, return False if expired"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        return self.age < self.lifetime and 0 <= self.x <= 800 and 0 <= self.y <= 600
    
    def draw(self, screen: pygame.Surface):
        """Draw bullet on screen"""
        pygame.draw.circle(screen, (255, 255, 0), (int(self.x), int(self.y)), 3)
    
    def draw_on_surface(self, surface: pygame.Surface):
        """Draw bullet on specific surface"""
        pygame.draw.circle(surface, (255, 255, 0), (int(self.x), int(self.y)), 3)

class Weapon:
    """
    Weapon system with shooting mechanics and cheat detection
    Includes detectable cheat behaviors for ML analysis
    """
    
    def __init__(self, owner):
        self.owner = owner
        
        # Weapon settings
        self.damage = 25
        self.range = 500
        self.fire_rate = 0.2  # Time between shots
        self.bullet_speed = 400
        self.recoil_amount = 0.1
        self.spread_amount = 0.05
        
        # Shooting state
        self.last_shot_time = 0
        self.recoil_offset = 0
        
        # Cheat flags
        self.no_recoil = False
        self.no_spread = False
        self.rapid_fire = False
        self.aimbot = False
        
        # Statistics
        self.shots_fired = 0
        self.shots_hit = 0
        
        print(f"[CHEAT_DETECTION] Weapon initialized for Player {self.owner.player_id}")
    
    def shoot(self, current_time: float, mouse_pos: Tuple[int, int], other_players: List) -> Optional[Bullet]:
        """Attempt to shoot a bullet"""
        # Calculate fire rate (may be modified by rapid fire cheat)
        current_fire_rate = self.fire_rate * (0.1 if self.rapid_fire else 1.0)
        
        if current_time - self.last_shot_time < current_fire_rate:
            return None
        
        self.last_shot_time = current_time
        self.shots_fired += 1
        
        if self.rapid_fire:
            print(f"[CHEAT_DETECTION] Rapid fire cheat detected - Player {self.owner.player_id}")
        
        # Calculate shoot direction
        shoot_angle = self.calculate_shoot_angle(mouse_pos, other_players)
        
        # Apply recoil if not disabled
        if not self.no_recoil:
            self.apply_recoil()
        else:
            print(f"[CHEAT_DETECTION] No recoil cheat detected - Player {self.owner.player_id}")
        
        # Create bullet
        bullet = Bullet(
            self.owner.x + math.cos(shoot_angle) * 20,
            self.owner.y + math.sin(shoot_angle) * 20,
            shoot_angle,
            self.bullet_speed,
            self.damage,
            self.owner.player_id
        )
        
        # Log shot for ML analysis
        self.log_shot(shoot_angle, other_players)
        
        return bullet
    
    def calculate_shoot_angle(self, mouse_pos: Tuple[int, int], other_players: List) -> float:
        """Calculate shooting angle with spread and aimbot"""
        # Base angle towards mouse
        dx = mouse_pos[0] - self.owner.x
        dy = mouse_pos[1] - self.owner.y
        base_angle = math.atan2(dy, dx)
        
        # Apply aimbot if enabled
        if self.aimbot:
            base_angle = self.get_aimbot_angle(other_players)
            print(f"[CHEAT_DETECTION] Aimbot cheat detected - Player {self.owner.player_id}")
        
        # Apply spread if not disabled
        if not self.no_spread:
            spread = random.uniform(-self.spread_amount, self.spread_amount)
            base_angle += spread
        else:
            print(f"[CHEAT_DETECTION] No spread cheat detected - Player {self.owner.player_id}")
        
        # Apply recoil offset
        base_angle += self.recoil_offset
        
        return base_angle
    
    def get_aimbot_angle(self, other_players: List) -> float:
        """Get aimbot angle to nearest enemy"""
        nearest_enemy = self.find_nearest_enemy(other_players)
        if nearest_enemy:
            dx = nearest_enemy.x - self.owner.x
            dy = nearest_enemy.y - self.owner.y
            target_angle = math.atan2(dy, dx)
            
            # Add some human-like smoothing to make it less obvious
            current_angle = self.owner.angle
            smoothed_angle = self.lerp_angle(current_angle, target_angle, 0.3)
            
            return smoothed_angle
        
        return self.owner.angle
    
    def find_nearest_enemy(self, other_players: List):
        """Find nearest enemy player"""
        nearest_enemy = None
        shortest_distance = float('inf')
        
        for player in other_players:
            if player == self.owner or not player.is_alive:
                continue
            
            distance = math.sqrt((player.x - self.owner.x)**2 + (player.y - self.owner.y)**2)
            if distance < shortest_distance and distance <= self.range:
                shortest_distance = distance
                nearest_enemy = player
        
        return nearest_enemy
    
    def lerp_angle(self, start: float, end: float, t: float) -> float:
        """Linear interpolation between angles"""
        diff = end - start
        while diff > math.pi:
            diff -= 2 * math.pi
        while diff < -math.pi:
            diff += 2 * math.pi
        return start + diff * t
    
    def apply_recoil(self):
        """Apply recoil to next shot"""
        self.recoil_offset = random.uniform(-self.recoil_amount, self.recoil_amount)
        # Decay recoil over time
        self.recoil_offset *= 0.8
    
    def log_shot(self, shoot_angle: float, other_players: List):
        """Log shot data for ML analysis"""
        nearest_enemy = self.find_nearest_enemy(other_players)
        enemy_distance = math.sqrt((nearest_enemy.x - self.owner.x)**2 + (nearest_enemy.y - self.owner.y)**2) if nearest_enemy else -1
        
        log_data = f"SHOT_DATA:Player={self.owner.player_id},Angle={shoot_angle:.3f},NearestEnemy={nearest_enemy.player_id if nearest_enemy else 'None'},Distance={enemy_distance:.1f},Cheats={self.get_cheat_status()}"
        print(f"[ML_DATA] {log_data}")
    
    def update_cheats(self):
        """Update cheat states from owner"""
        self.no_recoil = self.owner.no_recoil
        self.no_spread = self.owner.no_spread
        self.rapid_fire = self.owner.rapid_fire
        self.aimbot = self.owner.aimbot
    
    def get_cheat_status(self) -> str:
        """Get all active cheat states for ML analysis"""
        return f"NoRecoil:{self.no_recoil},NoSpread:{self.no_spread},RapidFire:{self.rapid_fire},Aimbot:{self.aimbot}"
    
    def has_active_cheats(self) -> bool:
        """Check if any weapon cheats are active"""
        return any([self.no_recoil, self.no_spread, self.rapid_fire, self.aimbot])
    
    def get_accuracy(self) -> float:
        """Get shooting accuracy for ML analysis"""
        if self.shots_fired == 0:
            return 0
        return (self.shots_hit / self.shots_fired) * 100
    
    def register_hit(self):
        """Register a successful hit"""
        self.shots_hit += 1
    
    def draw_on_surface(self, surface: pygame.Surface):
        """Draw weapon on specific surface"""
        # Draw weapon as a small line pointing in aim direction
        weapon_length = 25
        weapon_x = self.owner.x + math.cos(self.owner.angle) * weapon_length
        weapon_y = self.owner.y + math.sin(self.owner.angle) * weapon_length
        pygame.draw.line(surface, (150, 150, 150), (self.owner.x, self.owner.y), (weapon_x, weapon_y), 4)
