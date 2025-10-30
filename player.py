import pygame
from visual_effects import EnhancedColors, draw_enhanced_player

class Player:
    def __init__(self, maze, cell_size=30):
        """
        Initialize the player
        
        Args:
            maze: The maze object for collision detection
            cell_size: Size of maze cells in pixels
        """
        self.maze = maze
        self.cell_size = cell_size
        
        # Player appearance
        self.color = EnhancedColors.PLAYER_PRIMARY
        self.size = cell_size - 6  # Slightly smaller than cell to show borders
        
        # Trail effect tracking
        self.last_trail_time = 0
        self.trail_interval = 0.05  # Add trail every 50ms
        
        # Position (in pixels, floating point for smooth movement)
        start_grid_x, start_grid_y = maze.get_start_position()
        self.x = start_grid_x * cell_size + 3  # Center in cell with padding
        self.y = start_grid_y * cell_size + 3
        
        # Movement speed (pixels per frame)
        self.base_speed = 3.0
        self.speed = self.base_speed
        
        # Tile effect state
        self.current_tile_effect = None
        self.tile_effect_name = None
        self.speed_modifier = 1.0
        
        # Movement state
        self.moving_up = False
        self.moving_down = False
        self.moving_left = False
        self.moving_right = False
    
    def handle_input(self, keys):
        """
        Handle keyboard input for movement
        
        Args:
            keys: Pygame keys state from pygame.key.get_pressed()
        """
        if not keys:
            # Reset movement if no keys available
            self.moving_up = False
            self.moving_down = False
            self.moving_left = False
            self.moving_right = False
            return
        
        try:
            # WASD and Arrow keys (safer key checking)
            self.moving_up = keys[pygame.K_w] or keys[pygame.K_UP]
            self.moving_down = keys[pygame.K_s] or keys[pygame.K_DOWN]
            self.moving_left = keys[pygame.K_a] or keys[pygame.K_LEFT]
            self.moving_right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        except (IndexError, TypeError, KeyError) as e:
            # If there's any error with key access, reset movement
            print(f"Key handling error: {e}")
            self.moving_up = False
            self.moving_down = False
            self.moving_left = False
            self.moving_right = False
    
    def update(self, visual_effects=None, sound_manager=None):
        """Update player position based on input and collision detection
        
        Returns:
            str: Any special event that occurred (e.g., "trap_triggered")
        """
        # Store old position for trail effects and sound
        old_x, old_y = self.x, self.y
        
        # Calculate new position
        new_x = self.x
        new_y = self.y
        
        # Apply movement
        if self.moving_left:
            new_x -= self.speed
        if self.moving_right:
            new_x += self.speed
        if self.moving_up:
            new_y -= self.speed
        if self.moving_down:
            new_y += self.speed
        
        # Track if movement was blocked
        movement_blocked = False
        
        # Check collision for horizontal movement
        if new_x != self.x:
            if self.can_move_to(new_x, self.y):
                self.x = new_x
            else:
                movement_blocked = True
        
        # Check collision for vertical movement
        if new_y != self.y:
            if self.can_move_to(self.x, new_y):
                self.y = new_y
            else:
                movement_blocked = True
        
        # Update tile effects based on current position
        trap_result = self.update_tile_effects()
        
        # Return trap result if triggered
        if trap_result:
            return trap_result
        
        # Play collision sound if movement was blocked
        if movement_blocked and sound_manager:
            sound_manager.play_sound('wall_hit')
        
        # Add trail effect if player moved and visual effects are enabled
        if visual_effects and (self.x != old_x or self.y != old_y):
            import time
            current_time = time.time()
            if current_time - self.last_trail_time >= self.trail_interval:
                # Add trail particle at old position
                center_x = old_x + self.size // 2
                center_y = old_y + self.size // 2
                visual_effects.add_trail_particle(center_x, center_y, EnhancedColors.PLAYER_TRAIL)
                self.last_trail_time = current_time
    
    def can_move_to(self, pixel_x, pixel_y):
        """
        Check if the player can move to the given pixel position
        
        Args:
            pixel_x: X coordinate in pixels
            pixel_y: Y coordinate in pixels
            
        Returns:
            bool: True if movement is allowed, False if blocked by wall
        """
        # Calculate the corners of the player rectangle at the new position
        left = pixel_x
        right = pixel_x + self.size
        top = pixel_y
        bottom = pixel_y + self.size
        
        # Convert corners to grid coordinates
        grid_left = int(left // self.cell_size)
        grid_right = int(right // self.cell_size)
        grid_top = int(top // self.cell_size)
        grid_bottom = int(bottom // self.cell_size)
        
        # Check if any corner is in a wall or out of bounds
        corners = [
            (grid_left, grid_top),      # Top-left
            (grid_right, grid_top),     # Top-right
            (grid_left, grid_bottom),   # Bottom-left
            (grid_right, grid_bottom)   # Bottom-right
        ]
        
        for grid_x, grid_y in corners:
            # Check bounds
            if (grid_x < 0 or grid_x >= self.maze.cols or 
                grid_y < 0 or grid_y >= self.maze.rows):
                return False
            
            # Check if it's a wall
            if self.maze.is_wall(grid_x, grid_y):
                return False
        
        return True
    
    def get_grid_position(self):
        """
        Get the player's current position in grid coordinates
        
        Returns:
            tuple: (grid_x, grid_y) of the player's center
        """
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        grid_x = int(center_x // self.cell_size)
        grid_y = int(center_y // self.cell_size)
        return grid_x, grid_y
    
    def is_at_goal(self):
        """
        Check if the player has reached the goal (end position)
        
        Returns:
            bool: True if player is at the goal
        """
        player_grid_pos = self.get_grid_position()
        goal_pos = self.maze.get_end_position()
        return player_grid_pos == goal_pos
    
    def update_tile_effects(self):
        """Update player effects based on current tile
        
        Returns:
            str: "trap_triggered" if a trap was triggered, None otherwise
        """
        grid_x, grid_y = self.get_grid_position()
        tile_effects = self.maze.get_tile_effects(grid_x, grid_y)
        
        # Update speed based on tile
        self.speed_modifier = tile_effects["speed_modifier"]
        self.speed = self.base_speed * self.speed_modifier
        self.tile_effect_name = tile_effects["effect_name"]
        
        # Handle trap tiles
        if tile_effects.get("is_trap", False):
            return self.handle_trap_tile()
        
        return None
    
    def handle_trap_tile(self):
        """Handle stepping on a trap tile"""
        # Reset player to start position
        self.reset_position()
        # Clear any current effects
        self.speed_modifier = 1.0
        self.speed = self.base_speed
        self.tile_effect_name = None
        return "trap_triggered"
    
    def get_current_tile_effect(self):
        """Get information about current tile effect"""
        return {
            "effect_name": self.tile_effect_name,
            "speed_modifier": self.speed_modifier
        }
    
    def reset_position(self):
        """Reset player to the starting position"""
        start_grid_x, start_grid_y = self.maze.get_start_position()
        self.x = start_grid_x * self.cell_size + 3
        self.y = start_grid_y * self.cell_size + 3
        # Reset tile effects
        self.speed_modifier = 1.0
        self.speed = self.base_speed
        self.tile_effect_name = None
    
    def draw(self, screen, offset_x=0, offset_y=0):
        """
        Draw the player on the screen with enhanced visuals
        
        Args:
            screen: Pygame screen surface
            offset_x, offset_y: Offset for positioning (to match maze offset)
        """
        # Create rectangle for the player
        rect = pygame.Rect(
            offset_x + self.x, 
            offset_y + self.y, 
            self.size, 
            self.size
        )
        
        # Draw enhanced player
        draw_enhanced_player(screen, rect)
    
    def get_pixel_position(self):
        """
        Get the player's current pixel position
        
        Returns:
            tuple: (x, y) pixel coordinates
        """
        return self.x, self.y