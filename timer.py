import pygame
import time

class Timer:
    def __init__(self, duration=60):
        """
        Initialize the countdown timer
        
        Args:
            duration (int): Timer duration in seconds
        """
        self.duration = duration
        self.start_time = None
        self.remaining_time = duration
        self.is_running = False
        self.is_finished = False
        
        # Timer display settings
        self.font_size = 48
        self.font = pygame.font.Font(None, self.font_size)
        self.color_normal = (255, 255, 255)  # White
        self.color_warning = (255, 255, 0)   # Yellow (last 10 seconds)
        self.color_critical = (255, 0, 0)    # Red (last 5 seconds)
        
    def start(self):
        """Start the timer"""
        self.start_time = time.time()
        self.is_running = True
        self.is_finished = False
        self.remaining_time = self.duration
    
    def reset(self, new_duration=None):
        """Reset the timer to initial state with optional new duration"""
        if new_duration is not None:
            self.duration = new_duration
        self.start_time = None
        self.is_running = False
        self.is_finished = False
        self.remaining_time = self.duration
    
    def pause(self):
        """Pause the timer"""
        if self.is_running:
            self.is_running = False
            # Update remaining time when paused
            self.update()
    
    def resume(self):
        """Resume the timer"""
        if not self.is_running and not self.is_finished:
            # Adjust start time to account for the pause
            current_time = time.time()
            elapsed = self.duration - self.remaining_time
            self.start_time = current_time - elapsed
            self.is_running = True
    
    def update(self):
        """Update the timer (call this every frame)"""
        if self.is_running and self.start_time is not None:
            current_time = time.time()
            elapsed_time = current_time - self.start_time
            self.remaining_time = max(0, self.duration - elapsed_time)
            
            # Check if timer finished
            if self.remaining_time <= 0:
                self.is_finished = True
                self.is_running = False
                self.remaining_time = 0
    
    def get_time_string(self):
        """
        Get formatted time string for display
        
        Returns:
            str: Time in MM:SS format
        """
        minutes = int(self.remaining_time // 60)
        seconds = int(self.remaining_time % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def get_display_color(self):
        """
        Get the appropriate color for the timer display based on remaining time
        
        Returns:
            tuple: RGB color tuple
        """
        if self.remaining_time <= 5:
            return self.color_critical
        elif self.remaining_time <= 10:
            return self.color_warning
        else:
            return self.color_normal
    
    def is_time_up(self):
        """
        Check if the timer has finished
        
        Returns:
            bool: True if timer reached zero
        """
        return self.is_finished
    
    def get_remaining_time(self):
        """
        Get the remaining time in seconds
        
        Returns:
            float: Remaining time in seconds
        """
        return self.remaining_time
    
    def draw(self, screen, x=None, y=10):
        """
        Draw the timer on the screen
        
        Args:
            screen: Pygame screen surface
            x: X position (None for center)
            y: Y position from top
        """
        # Get time string and color
        time_text = self.get_time_string()
        color = self.get_display_color()
        
        # Create text surface
        text_surface = self.font.render(time_text, True, color)
        text_rect = text_surface.get_rect()
        
        # Position the text
        if x is None:
            # Center horizontally
            text_rect.centerx = screen.get_width() // 2
        else:
            text_rect.x = x
        text_rect.y = y
        
        # Draw background for better readability
        bg_rect = text_rect.inflate(20, 10)
        pygame.draw.rect(screen, (0, 0, 0, 128), bg_rect)
        pygame.draw.rect(screen, (100, 100, 100), bg_rect, 2)
        
        # Draw the text
        screen.blit(text_surface, text_rect)
    
    def draw_game_over_message(self, screen):
        """
        Draw the game over message when time is up
        
        Args:
            screen: Pygame screen surface
        """
        # Create overlay
        overlay = pygame.Surface(screen.get_size())
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Fonts
        big_font = pygame.font.Font(None, 84)
        medium_font = pygame.font.Font(None, 42)
        small_font = pygame.font.Font(None, 32)
        
        # "Game Over!" message with pulsing effect
        game_over_text = big_font.render("Game Over!", True, (255, 0, 0))
        game_over_glow = big_font.render("Game Over!", True, (150, 0, 0))
        
        # Position main text
        game_over_rect = game_over_text.get_rect()
        game_over_rect.center = (screen.get_width() // 2, screen.get_height() // 2 - 60)
        
        # Draw glow effect (offset copies)
        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            glow_rect = game_over_rect.copy()
            glow_rect.x += dx
            glow_rect.y += dy
            screen.blit(game_over_glow, glow_rect)
        
        # Draw main text
        screen.blit(game_over_text, game_over_rect)
        
        # "Time's Up!" subtitle
        subtitle_text = medium_font.render("Time's Up!", True, (255, 255, 255))
        subtitle_rect = subtitle_text.get_rect()
        subtitle_rect.center = (screen.get_width() // 2, screen.get_height() // 2 - 10)
        screen.blit(subtitle_text, subtitle_rect)
        
        # Encouraging message
        encourage_text = small_font.render("Don't give up! Try again!", True, (255, 255, 0))
        encourage_rect = encourage_text.get_rect()
        encourage_rect.center = (screen.get_width() // 2, screen.get_height() // 2 + 25)
        screen.blit(encourage_text, encourage_rect)
        
        # Instructions
        instruction_text = small_font.render("Press 'R' to restart or ESC to quit", True, (255, 255, 255))
        instruction_rect = instruction_text.get_rect()
        instruction_rect.center = (screen.get_width() // 2, screen.get_height() // 2 + 65)
        screen.blit(instruction_text, instruction_rect)
    
    def add_time(self, seconds):
        """
        Add time to the timer (for power-ups or penalties)
        
        Args:
            seconds (float): Seconds to add (can be negative)
        """
        if self.is_running:
            self.remaining_time = max(0, self.remaining_time + seconds)
            if self.remaining_time <= 0:
                self.is_finished = True
                self.is_running = False