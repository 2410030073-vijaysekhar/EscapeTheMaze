import pygame
from visual_effects import EnhancedColors

class HUD:
    def __init__(self, screen_width):
        """
        Initialize the HUD (Heads-Up Display)
        
        Args:
            screen_width: Width of the game screen for positioning
        """
        self.screen_width = screen_width
        
        # Fonts
        self.large_font = pygame.font.Font(None, 48)  # For timer
        self.medium_font = pygame.font.Font(None, 36)  # For power-ups
        self.small_font = pygame.font.Font(None, 24)   # For labels
        self.tiny_font = pygame.font.Font(None, 20)   # For tile effects
        
        # Enhanced colors
        self.bg_color = EnhancedColors.HUD_BACKGROUND
        self.border_color = EnhancedColors.HUD_BORDER
        self.text_color = EnhancedColors.TEXT_PRIMARY
        self.timer_normal = (255, 255, 255)    # White
        self.timer_warning = (255, 200, 0)     # Warmer yellow
        self.timer_critical = (255, 80, 80)    # Softer red
        self.powerup_color = (255, 215, 0)     # Gold
        
        # HUD dimensions and positioning
        self.hud_height = 80
        self.hud_y = 0
        self.padding = 15
        
        # Power-up tracking
        self.total_powerups_collected = 0
        
        # Completion message system
        self.completion_message = None
        self.completion_message_time = 0
        self.completion_message_duration = 3.0  # Show message for 3 seconds
        self.message_fade_alpha = 255
        
    def reset_powerup_count(self):
        """Reset the power-up counter for a new game"""
        self.total_powerups_collected = 0
    
    def add_powerup_collected(self):
        """Increment the power-up counter when one is collected"""
        self.total_powerups_collected += 1
    
    def show_completion_message(self, level, score, time_remaining):
        """
        Display a completion message in the dashboard
        
        Args:
            level: Level number that was completed
            score: Score achieved for the level
            time_remaining: Time remaining when completed
        """
        import time
        self.completion_message = {
            "level": level,
            "score": score, 
            "time": time_remaining,
            "text": f"Level {level} Complete!",
            "subtext": f"Score: {score} | Time: {time_remaining:.1f}s"
        }
        self.completion_message_time = time.time()
        self.message_fade_alpha = 255
    
    def show_trap_message(self):
        """Display a trap triggered message"""
        import time
        self.completion_message = {
            "level": 0,
            "score": 0,
            "time": 0,
            "text": "Trap Triggered!",
            "subtext": "Returned to start position",
            "type": "trap"
        }
        self.completion_message_time = time.time()
        self.completion_message_duration = 2.0  # Shorter duration for trap message
        self.message_fade_alpha = 255
    
    def show_level_advancement_message(self, level, level_info):
        """Display level advancement message"""
        import time
        self.completion_message = {
            "level": level,
            "score": 0,
            "time": 0,
            "text": f"Level {level} Starting!",
            "subtext": f"Size: {level_info['size']} | Difficulty: {level_info['difficulty']:.1f}x",
            "type": "level_advance"
        }
        self.completion_message_time = time.time()
        self.completion_message_duration = 2.5
        self.message_fade_alpha = 255
    
    def show_restart_message(self, level):
        """Display level restart message"""
        import time
        self.completion_message = {
            "level": level,
            "score": 0,
            "time": 0,
            "text": f"Level {level} Restarted",
            "subtext": "Good luck on your next attempt!",
            "type": "restart"
        }
        self.completion_message_time = time.time()
        self.completion_message_duration = 2.0
        self.message_fade_alpha = 255
    
    def show_powerup_message(self, powerup_name, powerup_type):
        """Display power-up collection message"""
        import time
        
        # Define power-up effects text
        if powerup_type == 1:  # POWERUP_DASH
            effect_text = "2x Speed for 3 seconds"
        else:  # POWERUP_TIME_FREEZE
            effect_text = "Timer frozen for 5 seconds"
        
        self.completion_message = {
            "level": 0,
            "score": 0,
            "time": 0,
            "text": f"{powerup_name} Collected!",
            "subtext": effect_text,
            "type": "powerup"
        }
        self.completion_message_time = time.time()
        self.completion_message_duration = 1.5  # Short duration for power-up messages
        self.message_fade_alpha = 255
    
    def update_completion_message(self):
        """Update completion message timing and fade effects"""
        if self.completion_message:
            import time
            elapsed = time.time() - self.completion_message_time
            
            if elapsed >= self.completion_message_duration:
                # Message expired
                self.completion_message = None
                self.message_fade_alpha = 255
            elif elapsed >= self.completion_message_duration * 0.7:
                # Fade out in last 30% of duration
                fade_progress = (elapsed - self.completion_message_duration * 0.7) / (self.completion_message_duration * 0.3)
                self.message_fade_alpha = int(255 * (1 - fade_progress))
            else:
                self.message_fade_alpha = 255
    
    def get_timer_color(self, remaining_time):
        """
        Get the appropriate color for the timer based on remaining time
        
        Args:
            remaining_time: Time remaining in seconds
            
        Returns:
            tuple: RGB color tuple
        """
        if remaining_time <= 5:
            return self.timer_critical
        elif remaining_time <= 10:
            return self.timer_warning
        else:
            return self.timer_normal
    
    def draw_background(self, screen):
        """
        Draw the HUD background
        
        Args:
            screen: Pygame screen surface
        """
        # Create HUD background rectangle
        hud_rect = pygame.Rect(0, self.hud_y, self.screen_width, self.hud_height)
        
        # Draw semi-transparent background
        hud_surface = pygame.Surface((self.screen_width, self.hud_height))
        hud_surface.set_alpha(180)
        hud_surface.fill((0, 0, 0))
        screen.blit(hud_surface, (0, self.hud_y))
        
        # Draw border
        pygame.draw.rect(screen, self.border_color, hud_rect, 2)
        
        # Draw separator line in the middle
        separator_x = self.screen_width // 2
        pygame.draw.line(screen, self.border_color, 
                        (separator_x, self.hud_y + 5), 
                        (separator_x, self.hud_y + self.hud_height - 5), 2)
    
    def draw_timer_section(self, screen, timer):
        """
        Draw the timer section of the HUD
        
        Args:
            screen: Pygame screen surface
            timer: Timer object
        """
        # Timer section is left half of HUD
        section_width = self.screen_width // 2
        
        # Get timer info
        time_string = timer.get_time_string()
        remaining_time = timer.get_remaining_time()
        timer_color = self.get_timer_color(remaining_time)
        
        # Draw "TIME" label
        label_text = self.small_font.render("TIME", True, self.text_color)
        label_rect = label_text.get_rect()
        label_rect.centerx = section_width // 2
        label_rect.y = self.hud_y + 8
        screen.blit(label_text, label_rect)
        
        # Draw timer value
        timer_text = self.large_font.render(time_string, True, timer_color)
        timer_rect = timer_text.get_rect()
        timer_rect.centerx = section_width // 2
        timer_rect.y = self.hud_y + 28
        screen.blit(timer_text, timer_rect)
    
    def draw_powerup_section(self, screen):
        """
        Draw the power-up collection section of the HUD
        
        Args:
            screen: Pygame screen surface
        """
        # Power-up section is right half of HUD
        section_width = self.screen_width // 2
        section_start_x = self.screen_width // 2
        
        # Draw "POWER-UPS" label
        label_text = self.small_font.render("POWER-UPS", True, self.text_color)
        label_rect = label_text.get_rect()
        label_rect.centerx = section_start_x + section_width // 2
        label_rect.y = self.hud_y + 8
        screen.blit(label_text, label_rect)
        
        # Draw power-up count with icon
        powerup_text = f"× {self.total_powerups_collected}"
        powerup_surface = self.medium_font.render(powerup_text, True, self.powerup_color)
        powerup_rect = powerup_surface.get_rect()
        powerup_rect.centerx = section_start_x + section_width // 2 + 15
        powerup_rect.y = self.hud_y + 35
        
        # Draw power-up icon (small colored square)
        icon_size = 20
        icon_rect = pygame.Rect(
            powerup_rect.x - 30, 
            powerup_rect.y + 5, 
            icon_size, 
            icon_size
        )
        
        # Draw icon with gradient effect (dash color)
        pygame.draw.rect(screen, (255, 165, 0), icon_rect)
        pygame.draw.rect(screen, (255, 200, 50), icon_rect.inflate(-6, -6))
        pygame.draw.rect(screen, (255, 255, 255), icon_rect, 2)
        
        # Draw power-up count text
        screen.blit(powerup_surface, powerup_rect)
    
    def draw_status_indicators(self, screen, powerup_manager):
        """
        Draw small status indicators for active power-ups
        
        Args:
            screen: Pygame screen surface
            powerup_manager: PowerUpManager object
        """
        if not powerup_manager.active_effects:
            return
        
        # Draw active effects as small indicators in the HUD
        indicator_y = self.hud_y + 60
        indicator_x = self.padding
        
        import time
        current_time = time.time()
        
        for effect_data in powerup_manager.active_effects.values():
            remaining_time = effect_data['end_time'] - current_time
            
            if remaining_time > 0:
                # Choose color and symbol based on effect type
                if effect_data['type'] == 'dash':
                    color = (255, 165, 0)  # Orange
                    symbol = "D"
                else:  # time_freeze
                    color = (0, 255, 255)  # Cyan
                    symbol = "T"
                
                # Draw small indicator with background
                indicator_text = f"{symbol}: {remaining_time:.1f}s"
                indicator_surface = self.small_font.render(indicator_text, True, color)
                
                # Draw background for better visibility
                text_rect = indicator_surface.get_rect()
                text_rect.x = indicator_x
                text_rect.y = indicator_y
                bg_rect = text_rect.inflate(4, 2)
                pygame.draw.rect(screen, (0, 0, 0, 128), bg_rect)
                pygame.draw.rect(screen, color, bg_rect, 1)
                
                screen.blit(indicator_surface, (indicator_x, indicator_y))
                
                indicator_x += 90  # Move to next position
    
    def draw(self, screen, timer, powerup_manager=None, level_info=None, player=None):
        """
        Draw the complete HUD with level and tile effect information
        
        Args:
            screen: Pygame screen surface
            timer: Timer object
            powerup_manager: PowerUpManager object (optional)
            level_info: Level information dict (optional)
            player: Player object for tile effects (optional)
        """
        # Draw background
        self.draw_background(screen)
        
        # Draw timer section
        self.draw_timer_section(screen, timer)
        
        # Draw power-up section
        self.draw_powerup_section(screen)
        
        # Draw status indicators if powerup_manager is provided
        if powerup_manager:
            self.draw_status_indicators(screen, powerup_manager)
        
        # Draw level information
        if level_info:
            self.draw_level_info(screen, level_info)
        
        # Draw current tile effect
        if player:
            self.draw_tile_effect(screen, player)
        
        # Update and draw completion message
        self.update_completion_message()
        if self.completion_message:
            self.draw_completion_message(screen)
    
    def draw_level_info(self, screen, level_info):
        """Draw current level information"""
        level_text = f"Level {level_info['level']}"
        level_surface = self.medium_font.render(level_text, True, self.powerup_color)
        level_rect = level_surface.get_rect()
        level_rect.topleft = (self.padding, self.padding + 45)
        screen.blit(level_surface, level_rect)
        
        # Draw maze size
        size_text = f"Size: {level_info['size']}"
        size_surface = self.tiny_font.render(size_text, True, self.text_color)
        size_rect = size_surface.get_rect()
        size_rect.topleft = (self.padding + level_rect.width + 20, self.padding + 50)
        screen.blit(size_surface, size_rect)
    
    def draw_tile_effect(self, screen, player):
        """Draw current tile effect information"""
        effect_info = player.get_current_tile_effect()
        if effect_info["effect_name"]:
            effect_name = effect_info["effect_name"]
            speed_mod = effect_info["speed_modifier"]
            
            # Color based on effect type
            if effect_name == "Slippery":
                color = (173, 216, 230)  # Light blue
            elif effect_name == "Speed Boost":
                color = (255, 165, 0)    # Orange
            elif effect_name == "Trap":
                color = (220, 20, 60)    # Crimson
            else:
                color = self.text_color
            
            effect_text = f"{effect_name} ({speed_mod:.1f}x)"
            effect_surface = self.tiny_font.render(effect_text, True, color)
            effect_rect = effect_surface.get_rect()
            effect_rect.topright = (self.screen_width - self.padding, self.padding + 50)
            screen.blit(effect_surface, effect_rect)
    
    def draw_completion_message(self, screen):
        """Draw completion message overlay on the dashboard"""
        if not self.completion_message:
            return
        
        # Create completion message area in the center-top of screen
        msg_width = 400
        msg_height = 100
        msg_x = (self.screen_width - msg_width) // 2
        msg_y = self.hud_height + 20  # Just below the HUD
        
        # Create semi-transparent background
        message_surface = pygame.Surface((msg_width, msg_height), pygame.SRCALPHA)
        bg_color = (0, 0, 0, 180)  # Semi-transparent black
        message_surface.fill(bg_color)
        
        # Determine colors based on message type
        message_type = self.completion_message.get("type", "completion")
        if message_type == "trap":
            border_color = (220, 20, 60)  # Crimson for trap
            main_color = (255, 80, 80)    # Light red
            glow_color = (150, 10, 30)    # Dark red glow
        elif message_type == "level_advance":
            border_color = (0, 191, 255)  # Deep sky blue for advancement
            main_color = (135, 206, 250)  # Light sky blue
            glow_color = (0, 100, 150)    # Dark blue glow
        elif message_type == "restart":
            border_color = (255, 165, 0)  # Orange for restart
            main_color = (255, 200, 100)  # Light orange
            glow_color = (150, 100, 0)    # Dark orange glow
        elif message_type == "powerup":
            border_color = (255, 215, 0)  # Gold for power-ups
            main_color = (255, 255, 100)  # Light yellow
            glow_color = (200, 150, 0)    # Dark gold glow
        else:  # completion
            border_color = (0, 255, 0)    # Green for completion
            main_color = (0, 255, 0)      # Bright green
            glow_color = (0, 150, 0)      # Dark green glow
        
        # Add gradient border effect
        pygame.draw.rect(message_surface, border_color, (0, 0, msg_width, msg_height), 3)
        
        # Render main completion text
        main_text = self.completion_message["text"]
        main_surface = self.large_font.render(main_text, True, main_color)
        main_surface.set_alpha(self.message_fade_alpha)
        main_rect = main_surface.get_rect(center=(msg_width // 2, msg_height // 2 - 15))
        
        # Render subtitle text
        sub_text = self.completion_message["subtext"]
        sub_surface = self.small_font.render(sub_text, True, (255, 255, 255))  # White
        sub_surface.set_alpha(self.message_fade_alpha)
        sub_rect = sub_surface.get_rect(center=(msg_width // 2, msg_height // 2 + 15))
        
        # Add glow effect to main text
        glow_surface = self.large_font.render(main_text, True, glow_color)
        glow_surface.set_alpha(self.message_fade_alpha // 3)
        
        # Draw glow (offset copies)
        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            glow_rect = main_rect.copy()
            glow_rect.x += dx
            glow_rect.y += dy
            message_surface.blit(glow_surface, glow_rect)
        
        # Draw texts on message surface
        message_surface.blit(main_surface, main_rect)
        message_surface.blit(sub_surface, sub_rect)
        
        # Apply overall fade to the entire message surface
        message_surface.set_alpha(self.message_fade_alpha)
        
        # Draw the message surface to screen
        screen.blit(message_surface, (msg_x, msg_y))
    
    def get_hud_height(self):
        """
        Get the height of the HUD for layout calculations
        
        Returns:
            int: Height of the HUD in pixels
        """
        return self.hud_height
    
    def update_powerup_count(self, powerup_manager):
        """
        Update power-up count based on collected power-ups
        
        Args:
            powerup_manager: PowerUpManager object
        """
        # Count collected power-ups
        collected_count = sum(1 for p in powerup_manager.power_ups if p.collected)
        self.total_powerups_collected = collected_count