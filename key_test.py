import pygame
import sys

# Simple key test program
pygame.init()

# Create a small test window
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Key Test - Press WASD or Arrow Keys")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

font = pygame.font.Font(None, 24)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Get current key states
    keys = pygame.key.get_pressed()
    
    # Clear screen
    screen.fill(BLACK)
    
    # Display title
    title = font.render("Press WASD or Arrow Keys (ESC to quit)", True, WHITE)
    screen.blit(title, (10, 10))
    
    # Check and display key states
    y_offset = 50
    
    # WASD keys
    if keys[pygame.K_w]:
        text = font.render("W key pressed - UP", True, GREEN)
        screen.blit(text, (10, y_offset))
    y_offset += 30
    
    if keys[pygame.K_a]:
        text = font.render("A key pressed - LEFT", True, GREEN)
        screen.blit(text, (10, y_offset))
    y_offset += 30
    
    if keys[pygame.K_s]:
        text = font.render("S key pressed - DOWN", True, GREEN)
        screen.blit(text, (10, y_offset))
    y_offset += 30
    
    if keys[pygame.K_d]:
        text = font.render("D key pressed - RIGHT", True, GREEN)
        screen.blit(text, (10, y_offset))
    y_offset += 30
    
    # Arrow keys
    if keys[pygame.K_UP]:
        text = font.render("UP Arrow pressed", True, BLUE)
        screen.blit(text, (220, 50))
    
    if keys[pygame.K_LEFT]:
        text = font.render("LEFT Arrow pressed", True, BLUE)
        screen.blit(text, (220, 80))
    
    if keys[pygame.K_DOWN]:
        text = font.render("DOWN Arrow pressed", True, BLUE)
        screen.blit(text, (220, 110))
    
    if keys[pygame.K_RIGHT]:
        text = font.render("RIGHT Arrow pressed", True, BLUE)
        screen.blit(text, (220, 140))
    
    # Show if no keys are pressed
    if not any([keys[pygame.K_w], keys[pygame.K_a], keys[pygame.K_s], keys[pygame.K_d],
                keys[pygame.K_UP], keys[pygame.K_DOWN], keys[pygame.K_LEFT], keys[pygame.K_RIGHT]]):
        text = font.render("No movement keys pressed", True, RED)
        screen.blit(text, (10, 200))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()