# Game Configuration Settings

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Maze settings
MAZE_COLUMNS = 20      # Number of columns in the maze grid
MAZE_ROWS = 15         # Number of rows in the maze grid
CELL_SIZE = 30         # Size of each maze cell in pixels

# Game settings
FPS = 60               # Frames per second
GAME_TIME_LIMIT = 60   # Time limit in seconds

# Timer settings
TIMER_FONT_SIZE = 48           # Font size for timer display
TIMER_WARNING_TIME = 10        # Show warning color when <= 10 seconds
TIMER_CRITICAL_TIME = 5        # Show critical color when <= 5 seconds

# HUD settings
HUD_HEIGHT = 80                # Height of the HUD bar
HUD_FONT_LARGE = 48           # Large font size (timer)
HUD_FONT_MEDIUM = 36          # Medium font size (power-ups)
HUD_FONT_SMALL = 24           # Small font size (labels)

# Player settings
PLAYER_SPEED = 3.0     # Player movement speed (pixels per frame)
PLAYER_SIZE_OFFSET = 6 # How much smaller player is than cell size

# Power-up settings
DASH_DURATION = 3.0            # Dash effect duration in seconds
DASH_SPEED_MULTIPLIER = 2.0    # Speed increase during dash
TIME_FREEZE_DURATION = 5.0     # Time freeze duration in seconds
POWERUP_SPAWN_RATE = 20        # 1 power-up per X valid cells

# Colors (R, G, B)
BACKGROUND_COLOR = (128, 128, 128)    # Gray background
WALL_COLOR = (50, 50, 50)             # Dark gray walls
PATH_COLOR = (255, 255, 255)          # White paths
START_COLOR = (0, 255, 0)             # Green start position
END_COLOR = (255, 0, 0)               # Red end position
PLAYER_COLOR = (0, 0, 255)            # Blue player
TEXT_COLOR = (255, 255, 255)          # White text

# Timer colors
TIMER_NORMAL_COLOR = (255, 255, 255)   # White (normal time)
TIMER_WARNING_COLOR = (255, 255, 0)    # Yellow (warning time)
TIMER_CRITICAL_COLOR = (255, 0, 0)     # Red (critical time)

# Enhanced Visual Settings
ENABLE_VISUAL_EFFECTS = True          # Enable enhanced visuals and effects
ENABLE_PLAYER_TRAILS = True           # Enable player movement trails
ENABLE_POWERUP_BLINKING = True        # Enable blinking power-ups
ENABLE_GLOWING_CELLS = True           # Enable glowing start/end cells
BACKGROUND_GRADIENT = True            # Enable gradient background

# Visual Effect Settings
TRAIL_LIFETIME = 0.5                  # How long trails last (seconds)
TRAIL_INTERVAL = 0.05                 # Time between trail particles (seconds)
BLINK_SPEED = 8.0                     # Power-up blink frequency
GLOW_SPEED = 3.0                      # Start/end cell glow frequency

# Power-up colors (enhanced)
DASH_COLOR = (255, 180, 0)            # Bright orange (dash power-up)
TIME_FREEZE_COLOR = (0, 200, 255)     # Bright cyan (time freeze power-up)

# HUD colors (enhanced)
HUD_BACKGROUND = (20, 20, 30)         # Dark blue-gray background
HUD_BORDER = (80, 80, 100)            # Light gray border
HUD_TEXT = (255, 255, 255)            # White text
HUD_POWERUP = (255, 215, 0)           # Gold (power-up counter)