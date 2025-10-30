import pygame
import math
import time

class VisualEffects:
    def __init__(self):
        """Initialize visual effects system"""
        self.effects = []
        self.particle_systems = []
        
    def add_trail_particle(self, x, y, color, lifetime=0.5):
        """Add a trail particle for player movement"""
        particle = {
            'x': x,
            'y': y,
            'color': color,
            'lifetime': lifetime,
            'max_lifetime': lifetime,
            'size': 3,
            'alpha': 255  # Initialize alpha value
        }
        self.particle_systems.append(particle)
    
    def update(self, dt):
        """Update all visual effects"""
        # Update particles
        self.particle_systems = [p for p in self.particle_systems 
                               if self.update_particle(p, dt)]
    
    def update_particle(self, particle, dt):
        """Update a single particle"""
        particle['lifetime'] -= dt
        if particle['lifetime'] <= 0:
            return False
        
        # Fade out over time
        fade_factor = particle['lifetime'] / particle['max_lifetime']
        particle['alpha'] = int(255 * fade_factor * 0.5)  # Semi-transparent trail
        particle['size'] = max(1, int(3 * fade_factor))
        
        return True
    
    def draw_particles(self, screen, offset_x=0, offset_y=0):
        """Draw all particles"""
        for particle in self.particle_systems:
            # Safety check for alpha property
            alpha = particle.get('alpha', 255)
            if alpha > 0:
                # Create a surface with per-pixel alpha
                particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
                color_with_alpha = (*particle['color'][:3], alpha)
                pygame.draw.circle(particle_surface, color_with_alpha, 
                                 (particle['size'], particle['size']), particle['size'])
                screen.blit(particle_surface, 
                          (offset_x + particle['x'] - particle['size'], 
                           offset_y + particle['y'] - particle['size']))


class EnhancedColors:
    """Enhanced color scheme for the game"""
    
    # Background colors
    BACKGROUND = (25, 25, 35)          # Dark blue-gray background
    BACKGROUND_GRADIENT_TOP = (35, 35, 45)
    BACKGROUND_GRADIENT_BOTTOM = (15, 15, 25)
    
    # Maze colors
    WALL_PRIMARY = (45, 45, 55)        # Dark gray walls
    WALL_SECONDARY = (55, 55, 65)      # Lighter gray for depth
    WALL_BORDER = (35, 35, 45)         # Even darker border
    
    PATH_PRIMARY = (220, 220, 230)     # Light gray paths
    PATH_SECONDARY = (200, 200, 210)   # Slightly darker for variation
    
    # Special cells
    START_PRIMARY = (50, 200, 50)      # Bright green start
    START_SECONDARY = (30, 150, 30)    # Darker green border
    START_GLOW = (100, 255, 100)       # Bright glow effect
    
    END_PRIMARY = (220, 50, 50)        # Bright red end
    END_SECONDARY = (180, 30, 30)      # Darker red border  
    END_GLOW = (255, 100, 100)         # Bright glow effect
    
    # Player colors
    PLAYER_PRIMARY = (50, 150, 255)    # Bright blue player
    PLAYER_SECONDARY = (30, 120, 200)  # Darker blue border
    PLAYER_TRAIL = (100, 180, 255)     # Light blue trail
    
    # Power-up colors
    DASH_PRIMARY = (255, 180, 0)       # Bright orange
    DASH_SECONDARY = (220, 140, 0)     # Darker orange
    DASH_GLOW = (255, 220, 100)        # Bright glow
    
    FREEZE_PRIMARY = (0, 200, 255)     # Bright cyan
    FREEZE_SECONDARY = (0, 150, 200)   # Darker cyan
    FREEZE_GLOW = (100, 230, 255)      # Bright glow
    
    # UI colors
    HUD_BACKGROUND = (20, 20, 30)      # Dark HUD background
    HUD_BORDER = (80, 80, 100)         # Light border
    TEXT_PRIMARY = (255, 255, 255)     # White text
    TEXT_ACCENT = (100, 200, 255)      # Blue accent text


def draw_gradient_background(screen):
    """Draw a subtle gradient background"""
    width, height = screen.get_size()
    
    # Create gradient from top to bottom
    for y in range(height):
        # Calculate blend factor (0.0 at top, 1.0 at bottom)
        blend = y / height
        
        # Interpolate between top and bottom colors
        r = int(EnhancedColors.BACKGROUND_GRADIENT_TOP[0] * (1 - blend) + 
                EnhancedColors.BACKGROUND_GRADIENT_BOTTOM[0] * blend)
        g = int(EnhancedColors.BACKGROUND_GRADIENT_TOP[1] * (1 - blend) + 
                EnhancedColors.BACKGROUND_GRADIENT_BOTTOM[1] * blend)
        b = int(EnhancedColors.BACKGROUND_GRADIENT_TOP[2] * (1 - blend) + 
                EnhancedColors.BACKGROUND_GRADIENT_BOTTOM[2] * blend)
        
        pygame.draw.line(screen, (r, g, b), (0, y), (width, y))


def draw_enhanced_wall(screen, rect):
    """Draw an enhanced wall with depth and texture"""
    # Main wall body
    pygame.draw.rect(screen, EnhancedColors.WALL_PRIMARY, rect)
    
    # Top and left highlights for 3D effect
    highlight_rect_top = pygame.Rect(rect.x, rect.y, rect.width, 2)
    highlight_rect_left = pygame.Rect(rect.x, rect.y, 2, rect.height)
    pygame.draw.rect(screen, EnhancedColors.WALL_SECONDARY, highlight_rect_top)
    pygame.draw.rect(screen, EnhancedColors.WALL_SECONDARY, highlight_rect_left)
    
    # Bottom and right shadows for depth
    shadow_rect_bottom = pygame.Rect(rect.x, rect.bottom - 2, rect.width, 2)
    shadow_rect_right = pygame.Rect(rect.right - 2, rect.y, 2, rect.height)
    pygame.draw.rect(screen, EnhancedColors.WALL_BORDER, shadow_rect_bottom)
    pygame.draw.rect(screen, EnhancedColors.WALL_BORDER, shadow_rect_right)


def draw_enhanced_path(screen, rect):
    """Draw an enhanced path with subtle variation"""
    # Alternate between two shades for checkerboard effect
    grid_x = rect.x // rect.width
    grid_y = rect.y // rect.height
    
    if (grid_x + grid_y) % 2 == 0:
        color = EnhancedColors.PATH_PRIMARY
    else:
        color = EnhancedColors.PATH_SECONDARY
    
    pygame.draw.rect(screen, color, rect)


def draw_glowing_cell(screen, rect, primary_color, secondary_color, glow_color, pulse_time):
    """Draw a cell with a pulsing glow effect"""
    # Calculate pulse factor for glow effect
    pulse_factor = 0.7 + 0.3 * abs(math.sin(pulse_time * 3))
    
    # Draw glow effect (larger rectangle)
    glow_size = int(4 * pulse_factor)
    glow_rect = rect.inflate(glow_size, glow_size)
    
    # Create glow surface with alpha
    glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
    glow_alpha = int(100 * pulse_factor)
    pygame.draw.rect(glow_surface, (*glow_color, glow_alpha), 
                    (0, 0, glow_rect.width, glow_rect.height))
    screen.blit(glow_surface, glow_rect.topleft)
    
    # Draw main cell
    pygame.draw.rect(screen, primary_color, rect)
    
    # Draw border
    pygame.draw.rect(screen, secondary_color, rect, 3)


def draw_enhanced_player(screen, rect, trail_effect=None):
    """Draw the player with enhanced visuals"""
    # Main player body
    pygame.draw.rect(screen, EnhancedColors.PLAYER_PRIMARY, rect)
    
    # Player border/outline
    pygame.draw.rect(screen, EnhancedColors.PLAYER_SECONDARY, rect, 3)
    
    # Inner highlight for 3D effect
    inner_rect = rect.inflate(-6, -6)
    if inner_rect.width > 0 and inner_rect.height > 0:
        pygame.draw.rect(screen, (100, 200, 255), inner_rect, 2)


def draw_blinking_powerup(screen, rect, primary_color, secondary_color, glow_color, blink_time):
    """Draw a power-up with blinking and glow effects"""
    # Calculate blink factor (faster blinking)
    blink_factor = abs(math.sin(blink_time * 8))  # Fast blink
    pulse_factor = 0.8 + 0.2 * abs(math.sin(blink_time * 4))  # Slower pulse
    
    # Only draw if in "on" phase of blink
    if blink_factor > 0.3:
        # Draw glow effect
        glow_size = int(6 * pulse_factor)
        glow_rect = rect.inflate(glow_size, glow_size)
        
        # Create glow surface
        glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
        glow_alpha = int(150 * pulse_factor * blink_factor)
        pygame.draw.rect(glow_surface, (*glow_color, glow_alpha), 
                        (0, 0, glow_rect.width, glow_rect.height))
        screen.blit(glow_surface, glow_rect.topleft)
        
        # Draw main power-up with pulsing size
        current_size = int(rect.width * pulse_factor)
        size_offset = (rect.width - current_size) // 2
        pulsing_rect = pygame.Rect(
            rect.x + size_offset,
            rect.y + size_offset,
            current_size,
            current_size
        )
        
        # Main body
        pygame.draw.rect(screen, primary_color, pulsing_rect)
        
        # Border
        pygame.draw.rect(screen, secondary_color, pulsing_rect, 2)
        
        # Inner highlight
        inner_rect = pulsing_rect.inflate(-4, -4)
        if inner_rect.width > 0 and inner_rect.height > 0:
            highlight_color = tuple(min(255, c + 50) for c in primary_color)
            pygame.draw.rect(screen, highlight_color, inner_rect)


def get_contrasting_background():
    """Get the contrasting background color"""
    return EnhancedColors.BACKGROUND