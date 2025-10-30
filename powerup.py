import pygame
import random
import time
from visual_effects import EnhancedColors, draw_blinking_powerup

# Power-up type constants
POWERUP_DASH = 'dash'
POWERUP_TIME_FREEZE = 'time_freeze'

class PowerUp:
    def __init__(self, x, y, power_type, cell_size=30):
        """
        Initialize a power-up
        
        Args:
            x, y: Grid coordinates
            power_type: Type of power-up ('dash' or 'time_freeze')
            cell_size: Size of maze cells
        """
        self.grid_x = x
        self.grid_y = y
        self.power_type = power_type
        self.cell_size = cell_size
        
        # Calculate pixel position (centered in cell)
        self.pixel_x = x * cell_size + cell_size // 4
        self.pixel_y = y * cell_size + cell_size // 4
        self.size = cell_size // 2  # Half the cell size
        
        # Power-up specific properties with enhanced colors
        if power_type == 'dash':
            self.color = EnhancedColors.DASH_PRIMARY
            self.secondary_color = EnhancedColors.DASH_SECONDARY
            self.glow_color = EnhancedColors.DASH_GLOW
            self.duration = 3.0  # 3 seconds
            self.speed_multiplier = 2.0
            self.description = "DASH"
        elif power_type == 'time_freeze':
            self.color = EnhancedColors.FREEZE_PRIMARY
            self.secondary_color = EnhancedColors.FREEZE_SECONDARY
            self.glow_color = EnhancedColors.FREEZE_GLOW
            self.duration = 5.0  # 5 seconds
            self.description = "TIME FREEZE"
        
        # Visual effects
        self.pulse_time = 0
        self.collected = False
    
    def update(self, dt):
        """Update power-up animations"""
        self.pulse_time += dt * 3  # Pulsing speed
    
    def check_collision(self, player):
        """
        Check if player collides with this power-up
        
        Args:
            player: Player object
            
        Returns:
            bool: True if collision detected
        """
        if self.collected:
            return False
        
        # Get player position
        player_x, player_y = player.get_pixel_position()
        player_size = player.size
        
        # Check if player rectangle overlaps with power-up rectangle
        player_right = player_x + player_size
        player_bottom = player_y + player_size
        powerup_right = self.pixel_x + self.size
        powerup_bottom = self.pixel_y + self.size
        
        return (player_x < powerup_right and
                player_right > self.pixel_x and
                player_y < powerup_bottom and
                player_bottom > self.pixel_y)
    
    def collect(self):
        """Mark power-up as collected"""
        self.collected = True
    
    def draw(self, screen, offset_x=0, offset_y=0):
        """
        Draw the power-up on screen with blinking effect
        
        Args:
            screen: Pygame screen surface
            offset_x, offset_y: Screen offset for positioning
        """
        if self.collected:
            return
        
        # Create rectangle
        rect = pygame.Rect(
            offset_x + self.pixel_x,
            offset_y + self.pixel_y,
            self.size,
            self.size
        )
        
        # Draw blinking power-up with enhanced visuals
        draw_blinking_powerup(screen, rect, self.color, self.secondary_color, 
                             self.glow_color, self.pulse_time)
        
        # Draw type indicator (small letter) - only when visible
        import math
        if abs(math.sin(self.pulse_time * 8)) > 0.3:  # Same blink timing
            font = pygame.font.Font(None, 16)
            if self.power_type == 'dash':
                text = font.render("D", True, (255, 255, 255))
            else:  # time_freeze
                text = font.render("T", True, (255, 255, 255))
            
            text_rect = text.get_rect()
            text_rect.center = rect.center
            screen.blit(text, text_rect)


class PowerUpManager:
    def __init__(self, maze):
        """
        Initialize the power-up manager
        
        Args:
            maze: Maze object to place power-ups in
        """
        self.maze = maze
        self.power_ups = []
        self.active_effects = {}  # Track active power-up effects
        self.collected_count = 0  # Track number of collected power-ups
        
        # Generate initial power-ups
        self.generate_power_ups()
    
    def generate_power_ups(self):
        """Generate power-ups in random valid locations"""
        self.power_ups.clear()
        
        # Find all valid positions (path cells, not start or end)
        valid_positions = []
        start_pos = self.maze.get_start_position()
        end_pos = self.maze.get_end_position()
        
        for y in range(self.maze.rows):
            for x in range(self.maze.cols):
                if (self.maze.is_path(x, y) and 
                    (x, y) != start_pos and 
                    (x, y) != end_pos):
                    valid_positions.append((x, y))
        
        # Place power-ups (about 1 per 20 valid cells, minimum 2, maximum 6)
        num_power_ups = max(2, min(6, len(valid_positions) // 20))
        
        if len(valid_positions) >= num_power_ups:
            selected_positions = random.sample(valid_positions, num_power_ups)
            
            for i, (x, y) in enumerate(selected_positions):
                # Alternate between dash and time_freeze, with slight bias toward dash
                power_type = 'dash' if i % 3 != 2 else 'time_freeze'
                power_up = PowerUp(x, y, power_type, self.maze.cell_size)
                self.power_ups.append(power_up)
    
    def update(self, dt, player, timer, sound_manager=None, hud=None):
        """
        Update power-ups and their effects
        
        Args:
            dt: Delta time since last frame
            player: Player object
            timer: Timer object
            sound_manager: SoundManager object for sound effects
            hud: HUD object for displaying messages
        """
        # Update power-up animations
        for power_up in self.power_ups:
            power_up.update(dt)
            
            # Check for collisions
            if not power_up.collected and power_up.check_collision(player):
                # Play collection sound
                if sound_manager:
                    sound_manager.play_sound('powerup_collect')
                
                # Show power-up collection message
                if hud:
                    powerup_name = "Dash" if power_up.power_type == POWERUP_DASH else "Time Freeze"
                    hud.show_powerup_message(powerup_name, power_up.power_type)
                
                self.activate_power_up(power_up, player, timer, sound_manager)
                power_up.collect()
                self.collected_count += 1  # Increment collected count
        
        # Update active effects
        current_time = time.time()
        effects_to_remove = []
        
        for effect_id, effect_data in self.active_effects.items():
            if current_time >= effect_data['end_time']:
                # Effect expired, remove it
                self.deactivate_effect(effect_data, player, timer)
                effects_to_remove.append(effect_id)
        
        for effect_id in effects_to_remove:
            del self.active_effects[effect_id]
    
    def activate_power_up(self, power_up, player, timer, sound_manager=None):
        """
        Activate a power-up effect
        
        Args:
            power_up: PowerUp object that was collected
            player: Player object
            timer: Timer object
            sound_manager: SoundManager object for sound effects
        """
        current_time = time.time()
        effect_id = f"{power_up.power_type}_{current_time}"
        
        if power_up.power_type == 'dash':
            # Increase player speed
            player.speed *= power_up.speed_multiplier
            
            # Play dash activation sound
            if sound_manager:
                sound_manager.play_sound('dash_activate')
            
            self.active_effects[effect_id] = {
                'type': 'dash',
                'end_time': current_time + power_up.duration,
                'speed_multiplier': power_up.speed_multiplier,
                'description': 'DASH ACTIVE!'
            }
            
        elif power_up.power_type == 'time_freeze':
            # Pause the timer
            timer.pause()
            
            # Play freeze activation sound
            if sound_manager:
                sound_manager.play_sound('freeze_activate')
            
            self.active_effects[effect_id] = {
                'type': 'time_freeze',
                'end_time': current_time + power_up.duration,
                'description': 'TIME FROZEN!'
            }
    
    def deactivate_effect(self, effect_data, player, timer):
        """
        Deactivate a power-up effect
        
        Args:
            effect_data: Effect data dictionary
            player: Player object
            timer: Timer object
        """
        if effect_data['type'] == 'dash':
            # Restore normal player speed
            player.speed /= effect_data['speed_multiplier']
            
        elif effect_data['type'] == 'time_freeze':
            # Resume the timer
            timer.resume()
    
    def draw(self, screen, offset_x=0, offset_y=0):
        """Draw all power-ups"""
        for power_up in self.power_ups:
            power_up.draw(screen, offset_x, offset_y)
    
    def draw_active_effects(self, screen):
        """Draw indicators for active power-up effects"""
        y_offset = 70  # Start below the timer
        
        for effect_data in self.active_effects.values():
            current_time = time.time()
            remaining_time = effect_data['end_time'] - current_time
            
            if remaining_time > 0:
                # Create effect text
                font = pygame.font.Font(None, 28)
                text = f"{effect_data['description']} ({remaining_time:.1f}s)"
                
                # Choose color based on effect type
                if effect_data['type'] == 'dash':
                    color = (255, 165, 0)  # Orange
                else:  # time_freeze
                    color = (0, 255, 255)  # Cyan
                
                # Render text with background
                text_surface = font.render(text, True, color)
                text_rect = text_surface.get_rect()
                text_rect.centerx = screen.get_width() // 2
                text_rect.y = y_offset
                
                # Draw background
                bg_rect = text_rect.inflate(10, 5)
                pygame.draw.rect(screen, (0, 0, 0, 128), bg_rect)
                pygame.draw.rect(screen, color, bg_rect, 2)
                
                # Draw text
                screen.blit(text_surface, text_rect)
                
                y_offset += 35
    
    def get_power_up_count(self):
        """Get the number of uncollected power-ups"""
        return sum(1 for p in self.power_ups if not p.collected)
    
    def reset(self):
        """Reset power-ups for new maze"""
        self.power_ups.clear()
        self.active_effects.clear()
        self.collected_count = 0  # Reset collected count
        self.generate_power_ups()