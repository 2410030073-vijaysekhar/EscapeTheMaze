import pygame
import sys
from maze import Maze
from player import Player
from timer import Timer
from powerup import PowerUpManager
from hud import HUD
from visual_effects import VisualEffects, draw_gradient_background, get_contrasting_background
from sound_manager import SoundManager

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Maze settings
MAZE_COLS = 20
MAZE_ROWS = 15
CELL_SIZE = 30

# Colors (using enhanced color scheme)
BACKGROUND_COLOR = get_contrasting_background()
WHITE = (255, 255, 255)

def show_start_screen(screen):
    """Display the start screen and wait for user to start the game"""
    clock = pygame.time.Clock()
    
    # Fonts for start screen
    title_font = pygame.font.Font(None, 64)
    subtitle_font = pygame.font.Font(None, 28)
    button_font = pygame.font.Font(None, 42)
    instruction_font = pygame.font.Font(None, 20)
    
    # Button properties
    button_width = 220
    button_height = 60
    button_x = SCREEN_WIDTH // 2 - button_width // 2
    button_y = SCREEN_HEIGHT // 2 - 50
    button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
    
    button_hover = False
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False  # User closed window
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    return True  # Start the game
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return True  # Start with Enter or Space
                elif event.key == pygame.K_ESCAPE:
                    return False  # Exit
        
        # Check if mouse is hovering over button
        mouse_pos = pygame.mouse.get_pos()
        button_hover = button_rect.collidepoint(mouse_pos)
        
        # Draw background
        draw_gradient_background(screen)
        
        # Draw title with glow effect
        title_text = "ESCAPE THE MAZE"
        title_surface = title_font.render(title_text, True, (0, 255, 0))
        title_glow = title_font.render(title_text, True, (0, 150, 0))
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 100))
        
        # Draw glow
        for dx in [-2, 2]:
            for dy in [-2, 2]:
                glow_rect = title_rect.copy()
                glow_rect.x += dx
                glow_rect.y += dy
                screen.blit(title_glow, glow_rect)
        screen.blit(title_surface, title_rect)
        
        # Draw subtitle
        subtitle_text = "Multi-Level Challenge"
        subtitle_surface = subtitle_font.render(subtitle_text, True, (255, 215, 0))
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, 140))
        screen.blit(subtitle_surface, subtitle_rect)
        
        # Draw start button
        button_color = (0, 200, 0) if button_hover else (0, 150, 0)
        border_color = (0, 255, 0) if button_hover else (0, 200, 0)
        
        pygame.draw.rect(screen, button_color, button_rect, border_radius=10)
        pygame.draw.rect(screen, border_color, button_rect, 3, border_radius=10)
        
        button_text = "START GAME"
        button_surface = button_font.render(button_text, True, WHITE)
        button_text_rect = button_surface.get_rect(center=button_rect.center)
        screen.blit(button_surface, button_text_rect)
        
        # Draw instructions in two columns
        left_instructions = [
            "Controls:",
            "WASD/Arrows - Move",
            "R - Restart Level",
            "M - Toggle Sound",
            "ESC - Quit"
        ]
        
        right_instructions = [
            "Objectives:",
            "Avoid Red Traps!",
            "Collect Power-ups!",
            "Reach Red Goal!",
            "Beat the Timer!"
        ]
        
        y_offset = 360
        left_x = SCREEN_WIDTH // 2 - 150
        right_x = SCREEN_WIDTH // 2 + 150
        
        for instruction in left_instructions:
            color = (255, 255, 100) if instruction == "Controls:" else (200, 200, 200)
            inst_surface = instruction_font.render(instruction, True, color)
            inst_rect = inst_surface.get_rect(center=(left_x, y_offset))
            screen.blit(inst_surface, inst_rect)
            y_offset += 22
        
        y_offset = 360
        for instruction in right_instructions:
            color = (255, 255, 100) if instruction == "Objectives:" else (200, 200, 200)
            inst_surface = instruction_font.render(instruction, True, color)
            inst_rect = inst_surface.get_rect(center=(right_x, y_offset))
            screen.blit(inst_surface, inst_rect)
            y_offset += 22
        
        # Draw hint at bottom
        hint_text = "Press ENTER or SPACE to start"
        hint_surface = instruction_font.render(hint_text, True, (150, 150, 150))
        hint_rect = hint_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        screen.blit(hint_surface, hint_rect)
        
        pygame.display.flip()
        clock.tick(60)
    
    return False

def main():
    """Main game function with multi-level support"""
    # Create the game window
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("EscapeTheMaze - Multi-Level Challenge")
    
    # Show start screen
    if not show_start_screen(screen):
        return  # User closed window or pressed ESC
    
    # Create a clock object to control frame rate
    clock = pygame.time.Clock()
    
    # Game state
    current_level = 1
    levels_completed = 0
    total_score = 0
    level_score = 0  # Store the level score when won
    
    # Create the maze with level support
    maze = Maze(MAZE_COLS, MAZE_ROWS, CELL_SIZE, current_level)
    
    # Create the player
    player = Player(maze, CELL_SIZE)
    
    # Create the timer (60 seconds base + level bonuses)
    timer_duration = 60 + min(current_level * 10, 60)  # Extra time for higher levels
    game_timer = Timer(timer_duration)
    game_timer.start()
    
    # Create power-up manager
    powerup_manager = PowerUpManager(maze)
    
    # Create HUD
    hud = HUD(SCREEN_WIDTH)
    
    # Create visual effects system
    visual_effects = VisualEffects()
    
    # Create sound manager
    sound_manager = SoundManager()
    
    # Create fonts for UI
    small_font = pygame.font.Font(None, 24)
    medium_font = pygame.font.Font(None, 32)
    
    # Camera offset for scrolling (initially centered)
    maze_width = maze.width
    maze_height = maze.height
    
    # Available screen space for maze (accounting for HUD)
    available_height = SCREEN_HEIGHT - hud.get_hud_height()
    
    # Initialize camera position
    camera_x = 0
    camera_y = 0
    
    # Game state
    game_over = False
    game_won = False
    
    # Game loop
    running = True
    print("Entering main game loop...")
    
    try:
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        # Press 'R' to restart current level or advance to next level
                        try:
                            sound_manager.play_sound('menu_action')
                            
                            if game_won:
                                # Advance to next level
                                current_level += 1
                                timer_duration = 60 + min(current_level * 10, 60)
                                maze.regenerate(current_level)
                                
                                # Show level advancement message
                                level_info = maze.get_level_info()
                                hud.show_level_advancement_message(current_level, level_info)
                                
                                print(f"Advancing to Level {current_level}")
                            else:
                                # Restart current level
                                maze.regenerate(current_level)
                                timer_duration = 60 + min(current_level * 10, 60)
                                
                                # Show restart message
                                hud.show_restart_message(current_level)
                                
                                print(f"Restarting Level {current_level}")
                            
                            # Reset game state
                            player.reset_position()
                            game_timer.reset(timer_duration)
                            game_timer.start()
                            powerup_manager.reset()
                            hud.reset_powerup_count()
                            visual_effects = VisualEffects()  # Reset visual effects too
                            game_over = False
                            game_won = False
                            
                            # Update window title with current level
                            pygame.display.set_caption(f"EscapeTheMaze - Level {current_level}")
                            
                        except Exception as e:
                            print(f"Error during restart: {e}")
                            # Continue running even if restart fails
                    elif event.key == pygame.K_m:
                        # Press 'M' to toggle sound
                        sound_manager.set_enabled(not sound_manager.is_enabled())
                        print(f"Sound {'enabled' if sound_manager.is_enabled() else 'disabled'}")
            
            # Update timer
            prev_time = game_timer.get_remaining_time()
            game_timer.update()
            curr_time = game_timer.get_remaining_time()
            
            # Play timer warning sounds
            if prev_time != curr_time:
                sound_manager.play_timer_sound(curr_time)
            
            # Calculate delta time for visual effects
            dt = clock.get_time() / 1000.0  # Convert milliseconds to seconds
            
            # Update visual effects
            visual_effects.update(dt)
            
            # Update power-ups with sound manager and HUD
            powerup_manager.update(dt, player, game_timer, sound_manager, hud)
            
            # Update HUD with current power-up count
            hud.update_powerup_count(powerup_manager)
            
            # Check for game over conditions
            if not game_over and not game_won:
                # Handle continuous key presses for smooth movement (only if game is active)
                try:
                    keys = pygame.key.get_pressed()
                    if keys:  # Make sure keys is not None
                        player.handle_input(keys)
                    
                    # Update player position with visual effects and sound
                    trap_result = player.update(visual_effects, sound_manager)
                    
                    # Handle trap tile effects
                    if trap_result == "trap_triggered":
                        sound_manager.play_sound('trap_trigger')
                        hud.show_trap_message()
                        print("Trap triggered! Returned to start.")
                except Exception as e:
                    print(f"Error in input handling: {e}")
                    # Continue running even if input handling fails
                
                # Update camera to follow player
                player_pixel_pos = player.get_pixel_position()
                maze_width = maze.width
                maze_height = maze.height
                available_height = SCREEN_HEIGHT - hud.get_hud_height()
                
                # Center camera on player, but clamp to maze boundaries
                target_camera_x = player_pixel_pos[0] - SCREEN_WIDTH // 2
                target_camera_y = player_pixel_pos[1] - (available_height + hud.get_hud_height()) // 2
                
                # Clamp camera so we don't show area outside the maze
                camera_x = max(0, min(target_camera_x, maze_width - SCREEN_WIDTH))
                camera_y = max(0, min(target_camera_y, maze_height - available_height))
                
                # If maze is smaller than screen, center it
                if maze_width < SCREEN_WIDTH:
                    camera_x = -(SCREEN_WIDTH - maze_width) // 2
                if maze_height < available_height:
                    camera_y = -(available_height - maze_height) // 2
                
                # Check win condition
                if player.is_at_goal():
                    game_won = True
                    game_timer.pause()
                    sound_manager.play_sound('victory')
                    
                    # Calculate level score ONCE and store it
                    time_remaining = game_timer.get_remaining_time()
                    level_score = int(time_remaining * 100 + powerup_manager.collected_count * 50)
                    total_score += level_score
                    levels_completed += 1
                    
                    # Show completion message in dashboard
                    hud.show_completion_message(current_level, level_score, time_remaining)
                    
                    print(f"Level {current_level} Complete! Score: {level_score}")
                    print(f"Total Score: {total_score}")
                
                # Check time up condition
                elif game_timer.is_time_up():
                    game_over = True
                    sound_manager.play_sound('game_over')
                    print("Time's up! Game over.")
        
            # Draw enhanced gradient background
            draw_gradient_background(screen)
            
            # Calculate screen offsets based on camera position
            offset_x = -camera_x
            offset_y = -camera_y + hud.get_hud_height()
            
            # Draw the maze with camera offset
            maze.draw(screen, offset_x, offset_y)
            
            # Draw a bright beacon at the goal location to make it visible
            end_pos = maze.get_end_position()
            if end_pos:
                beacon_x = end_pos[0] * CELL_SIZE + offset_x + CELL_SIZE // 2
                beacon_y = end_pos[1] * CELL_SIZE + offset_y + CELL_SIZE // 2
                # Only draw if on screen
                if 0 <= beacon_x <= SCREEN_WIDTH and hud.get_hud_height() <= beacon_y <= SCREEN_HEIGHT:
                    # Draw pulsing circle at goal
                    import math
                    pulse = abs(math.sin(pygame.time.get_ticks() / 200)) * 15 + 10
                    pygame.draw.circle(screen, (255, 0, 0), (int(beacon_x), int(beacon_y)), int(pulse), 3)
                    pygame.draw.circle(screen, (255, 100, 100), (int(beacon_x), int(beacon_y)), int(pulse * 0.7), 2)
            
            # Draw visual effects (trails) behind player
            visual_effects.draw_particles(screen, offset_x, offset_y)
            
            # Draw the player with enhanced visuals
            player.draw(screen, offset_x, offset_y)
            
            # Draw power-ups with blinking effects
            powerup_manager.draw(screen, offset_x, offset_y)
            
            # Draw the HUD (includes timer, power-up count, level info, and tile effects)
            level_info = maze.get_level_info()
            hud.draw(screen, game_timer, powerup_manager, level_info, player)
            
            # Draw minimap in top-right corner
            minimap_size = 150
            minimap_x = SCREEN_WIDTH - minimap_size - 10
            minimap_y = 10
            
            # Minimap background
            minimap_bg = pygame.Surface((minimap_size, minimap_size))
            minimap_bg.set_alpha(200)
            minimap_bg.fill((20, 20, 30))
            screen.blit(minimap_bg, (minimap_x, minimap_y))
            pygame.draw.rect(screen, (100, 100, 120), (minimap_x, minimap_y, minimap_size, minimap_size), 2)
            
            # Draw maze overview on minimap
            scale_x = minimap_size / maze.width
            scale_y = minimap_size / maze.height
            scale = min(scale_x, scale_y)
            
            # Draw end position
            end_pos = maze.get_end_position()
            if end_pos:
                end_mini_x = minimap_x + int(end_pos[0] * CELL_SIZE * scale)
                end_mini_y = minimap_y + int(end_pos[1] * CELL_SIZE * scale)
                pygame.draw.circle(screen, (255, 50, 50), (end_mini_x, end_mini_y), 4)
            
            # Draw player position on minimap
            player_pos = player.get_pixel_position()
            player_mini_x = minimap_x + int(player_pos[0] * scale)
            player_mini_y = minimap_y + int(player_pos[1] * scale)
            pygame.draw.circle(screen, (0, 255, 255), (player_mini_x, player_mini_y), 3)
            
            # Draw camera viewport on minimap
            view_rect_x = minimap_x + int(camera_x * scale)
            view_rect_y = minimap_y + int(camera_y * scale)
            view_rect_w = int(SCREEN_WIDTH * scale)
            view_rect_h = int((SCREEN_HEIGHT - hud.get_hud_height()) * scale)
            pygame.draw.rect(screen, (255, 255, 100), (view_rect_x, view_rect_y, view_rect_w, view_rect_h), 1)
            
            # Draw game over or win messages
            if game_over:
                game_timer.draw_game_over_message(screen)
            elif game_won:
                # Draw victory screen
                overlay = pygame.Surface(screen.get_size())
                overlay.set_alpha(180)
                overlay.fill((0, 0, 0))
                screen.blit(overlay, (0, 0))
                
                # Fonts (reuse global fonts and create big_font for title)
                big_font = pygame.font.Font(None, 84)
                
                # Level completion text with glow effect
                level_text = f"Level {current_level} Complete!"
                escaped_text = big_font.render(level_text, True, (0, 255, 0))
                escaped_glow = big_font.render(level_text, True, (0, 150, 0))
                
                # Position main text
                escaped_rect = escaped_text.get_rect()
                escaped_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80)
                
                # Draw glow effect (offset copies)
                for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
                    glow_rect = escaped_rect.copy()
                    glow_rect.x += dx
                    glow_rect.y += dy
                    screen.blit(escaped_glow, glow_rect)
                
                # Draw main text
                screen.blit(escaped_text, escaped_rect)
                
                # Display level stats (use stored level_score, don't recalculate)
                stats_y = SCREEN_HEIGHT // 2 - 30
                
                time_text = medium_font.render(f"Time Remaining: {game_timer.get_time_string()}", True, WHITE)
                time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
                screen.blit(time_text, time_rect)
                
                score_text = medium_font.render(f"Level Score: {level_score}", True, (255, 255, 0))
                score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 35))
                screen.blit(score_text, score_rect)
                
                total_text = small_font.render(f"Total Score: {total_score}", True, (255, 215, 0))
                total_rect = total_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 65))
                screen.blit(total_text, total_rect)
                
                # Level info
                level_info = maze.get_level_info()
                info_text = small_font.render(f"Maze Size: {level_info['size']} | Difficulty: {level_info['difficulty']:.1f}x", True, (200, 200, 200))
                info_rect = info_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + 90))
                screen.blit(info_text, info_rect)
                
                # Instructions
                instruction_text = small_font.render("Press 'R' to continue to next level or ESC to quit", True, WHITE)
                instruction_rect = instruction_text.get_rect()
                instruction_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 125)
                screen.blit(instruction_text, instruction_rect)
            
            # Update the display
            pygame.display.flip()
            
            # Control frame rate
            clock.tick(FPS)
            
    except Exception as e:
        print(f"Game crashed with error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
    
    finally:
        print("Exiting game...")
        # Quit the game
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()