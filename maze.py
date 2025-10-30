import random
import pygame
import time
import math
from visual_effects import (EnhancedColors, draw_enhanced_wall, draw_enhanced_path, 
                           draw_glowing_cell, get_contrasting_background)

# Tile type constants
TILE_WALL = 1
TILE_PATH = 0
TILE_SLIPPERY = 2  # Blue ice tiles - slower movement
TILE_SPEED = 3     # Orange boost tiles - faster movement
TILE_TRAP = 4      # Red trap tiles - reset position or damage
TILE_START = 5     # Green start tile
TILE_END = 6       # Red end tile

class MazeLevel:
    """Configuration for each maze level"""
    def __init__(self, level_num):
        self.level = level_num
        self.cols = min(20 + level_num * 2, 30)  # Increase maze size with level
        self.rows = min(15 + level_num * 2, 25)
        self.difficulty_multiplier = 1 + (level_num * 0.2)
        
        # Special tile percentages based on level
        self.slippery_chance = min(0.05 + level_num * 0.02, 0.15)  # Max 15%
        self.speed_chance = min(0.03 + level_num * 0.01, 0.10)     # Max 10%
        self.trap_chance = min(0.02 + level_num * 0.01, 0.08)      # Max 8%
        
        # Visual theme colors for this level
        self.theme_hue = (level_num * 60) % 360  # Different hue per level
        self.generate_level_colors()
    
    def generate_level_colors(self):
        """Generate color theme for this level"""
        hue = self.theme_hue
        
        # Convert HSV to RGB for different elements
        def hsv_to_rgb(h, s, v):
            h = h / 360.0
            c = v * s
            x = c * (1 - abs((h * 6) % 2 - 1))
            m = v - c
            
            if h < 1/6: r, g, b = c, x, 0
            elif h < 2/6: r, g, b = x, c, 0
            elif h < 3/6: r, g, b = 0, c, x
            elif h < 4/6: r, g, b = 0, x, c
            elif h < 5/6: r, g, b = x, 0, c
            else: r, g, b = c, 0, x
            
            return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
        
        # Generate themed colors
        self.wall_color = hsv_to_rgb(hue, 0.4, 0.3)
        self.path_color = hsv_to_rgb(hue, 0.2, 0.8)
        self.accent_color = hsv_to_rgb((hue + 120) % 360, 0.6, 0.9)
        self.background_color = hsv_to_rgb(hue, 0.1, 0.1)

class Maze:
    def __init__(self, cols=20, rows=15, cell_size=30, level=1):
        """
        Initialize the multi-level maze generator
        
        Args:
            cols (int): Number of columns in the maze
            rows (int): Number of rows in the maze
            cell_size (int): Size of each cell in pixels
            level (int): Current level number for difficulty scaling
        """
        self.level_config = MazeLevel(level)
        self.cols = self.level_config.cols
        self.rows = self.level_config.rows
        self.cell_size = cell_size
        self.width = self.cols * cell_size
        self.height = self.rows * cell_size
        self.current_level = level
        
        # Track guaranteed path cells to prevent traps/special tiles on them
        self.guaranteed_path_cells = set()
        
        # Animation state for fade-in effect
        self.fade_alpha = 0
        self.fade_speed = 5
        self.is_fading_in = True
        self.fade_start_time = time.time()
        
        # Enhanced colors from visual effects + level theming
        self.WALL_COLOR = self.level_config.wall_color
        self.PATH_COLOR = self.level_config.path_color
        self.ACCENT_COLOR = self.level_config.accent_color
        
        # Special tile colors
        self.SLIPPERY_COLOR = (173, 216, 230)  # Light blue
        self.SPEED_COLOR = (255, 165, 0)       # Orange
        self.TRAP_COLOR = (220, 20, 60)        # Crimson
        
        # Initialize the grid (using tile constants)
        self.grid = [[TILE_WALL for _ in range(self.cols)] for _ in range(self.rows)]
        
        # Start and end positions
        self.start_pos = (0, 0)  # Top-left corner
        self.end_pos = (self.cols - 1, self.rows - 1)  # Bottom-right corner
        
        # Generate the maze
        self.generate_maze()
    
    def generate_maze(self):
        """Generate a random maze using recursive backtracking algorithm with special tiles"""
        # Start fade-in animation
        self.fade_alpha = 0
        self.is_fading_in = True
        self.fade_start_time = time.time()
        
        # STEP 1: Generate maze using recursive backtracking FIRST
        print("STEP 1: Generating random maze paths...")
        stack = []
        
        # Start from a random position for variety
        start_positions = [(0, 0), (0, 2), (2, 0), (1, 1)]
        current = random.choice([p for p in start_positions if p[0] < self.cols and p[1] < self.rows])
        
        visited = set()
        visited.add(current)
        
        # Generate more paths for better connectivity (50% of cells)
        target_visits = self.cols * self.rows // 2
        
        while len(visited) < target_visits:
            neighbors = self.get_unvisited_neighbors(current, visited)
            
            if neighbors:
                # Choose a random neighbor
                next_cell = random.choice(neighbors)
                
                # Remove wall between current and next cell
                wall_x = (current[0] + next_cell[0]) // 2
                wall_y = (current[1] + next_cell[1]) // 2
                
                # Mark cells as paths
                self.grid[current[1]][current[0]] = TILE_PATH
                self.grid[next_cell[1]][next_cell[0]] = TILE_PATH
                if 0 <= wall_y < self.rows and 0 <= wall_x < self.cols:
                    self.grid[wall_y][wall_x] = TILE_PATH
                
                # Push current cell to stack
                stack.append(current)
                
                # Move to next cell
                current = next_cell
                visited.add(current)
            elif stack:
                # Backtrack
                current = stack.pop()
            else:
                # If no more cells to visit, start from a random unvisited cell
                unvisited = [(x, y) for x in range(0, self.cols, 2) 
                           for y in range(0, self.rows, 2) 
                           if (x, y) not in visited]
                if unvisited:
                    current = random.choice(unvisited)
                    visited.add(current)
                else:
                    break
        
        # STEP 2: Create additional random paths for variety
        print("STEP 2: Creating additional paths...")
        self.create_additional_paths()
        
        # STEP 3: Ensure start and end positions are reachable
        print("STEP 3: Ensuring start and end are connected...")
        self.grid[self.start_pos[1]][self.start_pos[0]] = TILE_START
        self.grid[self.end_pos[1]][self.end_pos[0]] = TILE_END
        
        # Verify connectivity and create path if needed
        self.ensure_connectivity()
        
        # STEP 4: Place special tiles (will avoid critical paths for traps)
        print("STEP 4: Placing special tiles...")
        self.place_special_tiles()
        
        # STEP 5: Final verification - ensure start and end are marked correctly
        self.grid[self.start_pos[1]][self.start_pos[0]] = TILE_START
        self.grid[self.end_pos[1]][self.end_pos[0]] = TILE_END
        
        print(f"✓ Maze generated. Start at {self.start_pos}, End at {self.end_pos}")
        if self.guaranteed_path_cells:
            print(f"✓ Protected path cells: {len(self.guaranteed_path_cells)}")
    
    def get_unvisited_neighbors(self, cell, visited):
        """Get unvisited neighbors that are 2 cells away (to create proper maze corridors)"""
        x, y = cell
        neighbors = []
        
        # Check 4 directions (up, down, left, right) with distance of 2
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if (0 <= nx < self.cols and 0 <= ny < self.rows and 
                (nx, ny) not in visited):
                neighbors.append((nx, ny))
        
        return neighbors
    
    def ensure_valid_path(self):
        """Ensure there's always a valid path from start to end using BFS"""
        from collections import deque
        
        # BFS to find if path exists
        queue = deque([self.start_pos])
        visited = {self.start_pos}
        parent = {self.start_pos: None}
        
        while queue:
            current = queue.popleft()
            
            if current == self.end_pos:
                # Path found! We're good
                return
            
            # Check all 4 directions
            x, y = current
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                
                if (0 <= nx < self.cols and 0 <= ny < self.rows and 
                    (nx, ny) not in visited and 
                    self.grid[ny][nx] != TILE_WALL):
                    visited.add((nx, ny))
                    parent[(nx, ny)] = current
                    queue.append((nx, ny))
        
        # No path found! Create a direct path from start to end
        print("No valid path found! Creating guaranteed path...")
        self.create_guaranteed_path()
    
    def ensure_connectivity(self):
        """Ensure start and end are connected, create minimal path if not"""
        from collections import deque
        
        # BFS to find if path exists AND record the actual path
        queue = deque([self.start_pos])
        visited = {self.start_pos}
        parent = {self.start_pos: None}
        
        while queue:
            current = queue.popleft()
            
            if current == self.end_pos:
                # Path found! Record all cells in the path for protection
                self.guaranteed_path_cells.clear()
                path_length = 0
                pos = current
                
                # Backtrack to record the entire path
                while pos is not None:
                    self.guaranteed_path_cells.add(pos)
                    path_length += 1
                    pos = parent[pos]
                
                print(f"  ✓ Path exists from start to end ({path_length} steps)")
                print(f"  ✓ Protecting {len(self.guaranteed_path_cells)} cells from traps")
                return
            
            # Check all 4 directions
            x, y = current
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                
                if (0 <= nx < self.cols and 0 <= ny < self.rows and 
                    (nx, ny) not in visited and 
                    self.grid[ny][nx] != TILE_WALL):
                    visited.add((nx, ny))
                    parent[(nx, ny)] = current
                    queue.append((nx, ny))
        
        # No path found! Create a minimal connecting path
        print("  ⚠ No path found! Creating minimal connection...")
        self.create_minimal_path()
    
    def create_minimal_path(self):
        """Create a minimal path from start to end using A* pathfinding through walls"""
        from collections import deque
        import heapq
        
        # A* to find shortest path through walls
        start = self.start_pos
        end = self.end_pos
        
        # Priority queue: (f_score, counter, position, path)
        counter = 0
        heap = [(0, counter, start, [start])]
        visited = {start}
        
        while heap:
            f_score, _, current, path = heapq.heappop(heap)
            
            if current == end:
                # Found path! Convert walls to paths along this route
                print(f"  ✓ Creating path with {len(path)} cells")
                for pos in path:
                    x, y = pos
                    if self.grid[y][x] == TILE_WALL:
                        self.grid[y][x] = TILE_PATH
                    self.guaranteed_path_cells.add(pos)
                return
            
            x, y = current
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                
                if 0 <= nx < self.cols and 0 <= ny < self.rows and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    new_path = path + [(nx, ny)]
                    
                    # Manhattan distance heuristic
                    h_score = abs(nx - end[0]) + abs(ny - end[1])
                    g_score = len(new_path)
                    f_score = g_score + h_score
                    
                    counter += 1
                    heapq.heappush(heap, (f_score, counter, (nx, ny), new_path))
    
    def create_guaranteed_path(self):
        """OLD METHOD - kept for compatibility but simplified"""
        # This is now only called if ensure_connectivity fails
        x, y = self.start_pos
        end_x, end_y = self.end_pos
        
        self.guaranteed_path_cells.clear()
        
        # Simple L-shaped path
        current_y = y
        for current_x in range(x, end_x + 1):
            self.grid[current_y][current_x] = TILE_PATH
            self.guaranteed_path_cells.add((current_x, current_y))
            
        current_x = end_x
        for current_y in range(y, end_y + 1):
            self.grid[current_y][current_x] = TILE_PATH
            self.guaranteed_path_cells.add((current_x, current_y))
        
        self.grid[self.start_pos[1]][self.start_pos[0]] = TILE_START
        self.grid[end_y][end_x] = TILE_END
    
    def create_additional_paths(self):
        """Create some additional random paths to make the maze more interesting"""
        num_additional_paths = (self.cols * self.rows) // 20
        
        for _ in range(num_additional_paths):
            x = random.randint(1, self.cols - 2)
            y = random.randint(1, self.rows - 2)
            self.grid[y][x] = TILE_PATH
    
    def place_special_tiles(self):
        """Place special tiles throughout the maze based on level configuration"""
        # Get all path positions (excluding start, end, AND guaranteed path cells)
        path_positions = []
        guaranteed_path_positions = []
        
        for row in range(self.rows):
            for col in range(self.cols):
                if (self.grid[row][col] == TILE_PATH and 
                    (col, row) != self.start_pos and 
                    (col, row) != self.end_pos):
                    if (col, row) in self.guaranteed_path_cells:
                        # This is on the guaranteed path - only allow non-trap tiles
                        guaranteed_path_positions.append((col, row))
                    else:
                        # Regular path - allow any special tile
                        path_positions.append((col, row))
        
        if not path_positions and not guaranteed_path_positions:
            return
        
        # Calculate number of each special tile type
        total_paths = len(path_positions) + len(guaranteed_path_positions)
        num_slippery = int(total_paths * self.level_config.slippery_chance)
        num_speed = int(total_paths * self.level_config.speed_chance)
        num_trap = int(total_paths * self.level_config.trap_chance)
        
        # Randomly place slippery tiles (can be on guaranteed path)
        all_positions = path_positions + guaranteed_path_positions
        for _ in range(num_slippery):
            if all_positions:
                pos = random.choice(all_positions)
                all_positions.remove(pos)
                if pos in path_positions:
                    path_positions.remove(pos)
                if pos in guaranteed_path_positions:
                    guaranteed_path_positions.remove(pos)
                self.grid[pos[1]][pos[0]] = TILE_SLIPPERY
        
        # Randomly place speed tiles (can be on guaranteed path)
        all_positions = path_positions + guaranteed_path_positions
        for _ in range(num_speed):
            if all_positions:
                pos = random.choice(all_positions)
                all_positions.remove(pos)
                if pos in path_positions:
                    path_positions.remove(pos)
                if pos in guaranteed_path_positions:
                    guaranteed_path_positions.remove(pos)
                self.grid[pos[1]][pos[0]] = TILE_SPEED
        
        # Randomly place trap tiles (ONLY on non-guaranteed path positions)
        for _ in range(num_trap):
            if path_positions:  # Only use path_positions, NOT guaranteed_path_positions
                pos = random.choice(path_positions)
                path_positions.remove(pos)
                self.grid[pos[1]][pos[0]] = TILE_TRAP
        
        print(f"Placed special tiles - Slippery: {num_slippery}, Speed: {num_speed}, Traps: {num_trap} (traps avoid guaranteed path)")
    
    def is_wall(self, x, y):
        """Check if the given grid position is a wall"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            return self.grid[y][x] == TILE_WALL
        return True  # Out of bounds is considered a wall
    
    def is_path(self, x, y):
        """Check if the given grid position is traversable (not a wall)"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            return self.grid[y][x] != TILE_WALL
        return False
    
    def get_tile_type(self, x, y):
        """Get the tile type at the given position"""
        if 0 <= x < self.cols and 0 <= y < self.rows:
            return self.grid[y][x]
        return TILE_WALL
    
    def get_tile_effects(self, x, y):
        """Get movement effects for the tile at position (x, y)"""
        tile_type = self.get_tile_type(x, y)
        
        if tile_type == TILE_SLIPPERY:
            return {"speed_modifier": 0.5, "effect_name": "Slippery"}
        elif tile_type == TILE_SPEED:
            return {"speed_modifier": 1.5, "effect_name": "Speed Boost"}
        elif tile_type == TILE_TRAP:
            return {"speed_modifier": 1.0, "effect_name": "Trap", "is_trap": True}
        else:
            return {"speed_modifier": 1.0, "effect_name": None}
    
    def pixel_to_grid(self, pixel_x, pixel_y):
        """Convert pixel coordinates to grid coordinates"""
        grid_x = pixel_x // self.cell_size
        grid_y = pixel_y // self.cell_size
        return grid_x, grid_y
    
    def grid_to_pixel(self, grid_x, grid_y):
        """Convert grid coordinates to pixel coordinates (top-left of cell)"""
        pixel_x = grid_x * self.cell_size
        pixel_y = grid_y * self.cell_size
        return pixel_x, pixel_y
    
    def update_fade_animation(self):
        """Update the fade-in animation"""
        if self.is_fading_in:
            elapsed = time.time() - self.fade_start_time
            self.fade_alpha = min(255, int(elapsed * self.fade_speed * 255))
            if self.fade_alpha >= 255:
                self.is_fading_in = False
    
    def draw_special_tile(self, screen, rect, tile_type, current_time):
        """Draw special tile types with unique visual effects"""
        if tile_type == TILE_SLIPPERY:
            # Ice-like slippery tile with shimmer effect
            shimmer = int(128 + 127 * math.sin(current_time * 4))
            ice_color = (min(255, 173 + shimmer // 4), min(255, 216 + shimmer // 8), min(255, 230 + shimmer // 6))
            pygame.draw.rect(screen, ice_color, rect)
            # Add ice crystal pattern
            pygame.draw.lines(screen, (200, 230, 255), False, [
                (rect.x + 5, rect.y + 5), (rect.x + rect.width - 5, rect.y + rect.height - 5),
                (rect.x + rect.width - 5, rect.y + 5), (rect.x + 5, rect.y + rect.height - 5)
            ], 2)
            
        elif tile_type == TILE_SPEED:
            # Speed boost tile with pulsing orange glow
            pulse = int(128 + 127 * math.sin(current_time * 6))
            speed_color = (255, min(255, 165 + pulse // 4), min(255, pulse // 2))
            pygame.draw.rect(screen, speed_color, rect)
            # Add arrow pattern
            center_x, center_y = rect.centerx, rect.centery
            points = [
                (center_x - 8, center_y), (center_x + 4, center_y - 6),
                (center_x + 4, center_y - 2), (center_x + 8, center_y - 2),
                (center_x + 8, center_y + 2), (center_x + 4, center_y + 2),
                (center_x + 4, center_y + 6)
            ]
            pygame.draw.polygon(screen, (255, 255, 255), points)
            
        elif tile_type == TILE_TRAP:
            # Dangerous trap tile with warning colors
            danger_pulse = int(100 + 155 * abs(math.sin(current_time * 8)))
            trap_color = (min(255, danger_pulse + 100), 20, 60)
            pygame.draw.rect(screen, trap_color, rect)
            # Add warning X pattern
            pygame.draw.lines(screen, (255, 255, 0), False, [
                (rect.x + 4, rect.y + 4), (rect.x + rect.width - 4, rect.y + rect.height - 4)
            ], 3)
            pygame.draw.lines(screen, (255, 255, 0), False, [
                (rect.x + rect.width - 4, rect.y + 4), (rect.x + 4, rect.y + rect.height - 4)
            ], 3)
    
    def draw(self, screen, offset_x=0, offset_y=0):
        """
        Draw the maze on the given screen with enhanced visuals and animations
        
        Args:
            screen: Pygame screen surface
            offset_x, offset_y: Offset for positioning the maze
        """
        current_time = time.time()
        self.update_fade_animation()
        
        # Create a surface for the entire maze to apply fade effect
        maze_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        for row in range(self.rows):
            for col in range(self.cols):
                x = col * self.cell_size
                y = row * self.cell_size
                
                # Create rectangle for the cell
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                tile_type = self.grid[row][col]
                
                # Draw based on cell type with enhanced visuals
                if tile_type == TILE_START:
                    # Glowing start cell with level theming
                    draw_glowing_cell(maze_surface, rect, 
                                    EnhancedColors.START_PRIMARY,
                                    EnhancedColors.START_SECONDARY,
                                    EnhancedColors.START_GLOW,
                                    current_time)
                elif tile_type == TILE_END:
                    # Glowing end cell with level theming
                    draw_glowing_cell(maze_surface, rect,
                                    EnhancedColors.END_PRIMARY,
                                    EnhancedColors.END_SECONDARY,
                                    EnhancedColors.END_GLOW,
                                    current_time)
                elif tile_type == TILE_WALL:
                    # Enhanced wall with level theme colors
                    wall_color = self.WALL_COLOR
                    pygame.draw.rect(maze_surface, wall_color, rect)
                    # Add 3D effect
                    highlight_color = tuple(min(255, c + 40) for c in wall_color)
                    shadow_color = tuple(max(0, c - 40) for c in wall_color)
                    pygame.draw.line(maze_surface, highlight_color, 
                                   (rect.x, rect.y), (rect.x + rect.width, rect.y), 2)
                    pygame.draw.line(maze_surface, highlight_color, 
                                   (rect.x, rect.y), (rect.x, rect.y + rect.height), 2)
                    pygame.draw.line(maze_surface, shadow_color, 
                                   (rect.x + rect.width, rect.y), (rect.x + rect.width, rect.y + rect.height), 2)
                    pygame.draw.line(maze_surface, shadow_color, 
                                   (rect.x, rect.y + rect.height), (rect.x + rect.width, rect.y + rect.height), 2)
                elif tile_type == TILE_PATH:
                    # Enhanced path with level theme
                    path_color = self.PATH_COLOR
                    pygame.draw.rect(maze_surface, path_color, rect)
                else:
                    # Special tiles (slippery, speed, trap)
                    self.draw_special_tile(maze_surface, rect, tile_type, current_time)
        
        # Apply fade-in effect
        if self.is_fading_in or self.fade_alpha < 255:
            maze_surface.set_alpha(self.fade_alpha)
        
        # Draw the maze surface to the screen
        screen.blit(maze_surface, (offset_x, offset_y))
    
    def get_start_position(self):
        """Get the start position in grid coordinates"""
        return self.start_pos
    
    def get_end_position(self):
        """Get the end position in grid coordinates"""
        return self.end_pos
    
    def regenerate(self, new_level=None):
        """Generate a new random maze, optionally for a new level"""
        if new_level is not None:
            self.current_level = new_level
            self.level_config = MazeLevel(new_level)
            self.cols = self.level_config.cols
            self.rows = self.level_config.rows
            self.width = self.cols * self.cell_size
            self.height = self.rows * self.cell_size
            
            # Update themed colors
            self.WALL_COLOR = self.level_config.wall_color
            self.PATH_COLOR = self.level_config.path_color
            self.ACCENT_COLOR = self.level_config.accent_color
            
            # Update start and end positions for new maze size
            self.start_pos = (0, 0)
            self.end_pos = (self.cols - 1, self.rows - 1)
        
        # Reset the grid
        self.grid = [[TILE_WALL for _ in range(self.cols)] for _ in range(self.rows)]
        
        # Generate new maze
        self.generate_maze()
    
    def get_level_info(self):
        """Get information about the current level"""
        return {
            "level": self.current_level,
            "size": f"{self.cols}x{self.rows}",
            "difficulty": self.level_config.difficulty_multiplier,
            "special_tiles": {
                "slippery": f"{self.level_config.slippery_chance:.1%}",
                "speed": f"{self.level_config.speed_chance:.1%}",
                "trap": f"{self.level_config.trap_chance:.1%}"
            }
        }
    
    def is_animation_complete(self):
        """Check if the fade-in animation is complete"""
        return not self.is_fading_in and self.fade_alpha >= 255