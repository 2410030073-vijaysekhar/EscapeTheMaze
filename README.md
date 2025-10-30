# EscapeTheMaze

A Python maze game built with Pygame featuring procedurally generated mazes, power-ups, and enhanced visual effects.

## Installation

1. Make sure you have Python installed on your system
2. Install pygame:
   ```
   pip install pygame
   ```
   or
   ```
   py -m pip install pygame
   ```

## How to Run

1. Navigate to the project directory
2. Run the game:
   ```
   python main.py
   ```
   or
   ```
   py main.py
   ```

## Controls

- **WASD** or **Arrow Keys** - Move the player
- **R** - Regenerate a new random maze
- **ESC** - Quit the game

## Project Structure

- `main.py` - Main game file with Pygame initialization and game loop
- `maze.py` - Maze class for generating and rendering random mazes
- `player.py` - Player class with movement and collision detection
- `timer.py` - Timer class for countdown functionality and game states
- `powerup.py` - Power-up system with special abilities and effects
- `hud.py` - Heads-Up Display for game information and status
- `visual_effects.py` - Enhanced visual effects and color schemes
- `config.py` - Configuration settings for the game
- `requirements.txt` - List of required Python packages
- `README.md` - This file

## Features

- 800x600 game window with centered maze display
- 60 FPS smooth gameplay
- Random maze generation using recursive backtracking algorithm
- 20x15 grid layout with 30px cells
- **Player Character:**
  - Blue rectangular player sprite
  - Smooth WASD/Arrow key movement
  - Precise collision detection with walls
  - Automatic positioning at maze start
- **Power-Up System:**
  - **Dash (Orange "D")**: 2x speed boost for 3 seconds
  - **Time Freeze (Cyan "T")**: Stops countdown timer for 5 seconds
  - Randomly placed throughout maze (2-6 per maze)
  - Pulsing animation and glow effects
  - Collision detection for pickup
  - Active effect indicators with countdown
- **Enhanced Visual System:**
  - **Background**: Subtle gradient from dark blue-gray to darker tones
  - **Walls**: 3D-effect dark gray with highlight/shadow borders
  - **Paths**: Alternating light gray shades for subtle checkerboard pattern
  - **START Cell**: Pulsing green glow effect with bright highlights
  - **GOAL Cell**: Pulsing red glow effect with bright highlights
  - **Player**: Bright blue with 3D borders and light blue trail particles
  - **Power-ups**: Blinking effects with colored glows (orange/cyan)
- **Visual Effects:**
  - **Player Trails**: Light blue particles follow player movement
  - **Glowing Cells**: Animated pulse effects on start/goal positions
  - **Blinking Power-ups**: Fast blink cycle with glow effects for visibility
  - **Contrasting Colors**: Optimized color scheme for clear gameplay visibility
- **HUD (Heads-Up Display):**
  - Clean top-screen interface with game information
  - **Timer Section**: 60-second countdown with color coding
    - White (normal) → Yellow (≤10s warning) → Red (≤5s critical)
  - **Power-Up Counter**: Track collected power-ups with gold icon
  - **Active Effects**: Real-time display of active power-up effects
  - Semi-transparent background with clear typography
- **Timer System:**
  - Real-time countdown with visual feedback
  - Game over when timer reaches zero
- **Game States:**
  - **Playing**: Navigate the maze within time limit
  - **Victory**: "You Escaped!" with remaining time and bonus points
  - **Game Over**: "Game Over!" when time runs out
  - **Restart**: Press 'R' from any state to generate new maze and reset timer
- **Interactive Features:**
  - Live maze regeneration and timer reset (press 'R')
  - Responsive controls and movement
  - Clear on-screen instructions and game state messages

## How to Play

1. **Objective**: Navigate the blue player from the green START cell to the red GOAL cell
2. **Time Limit**: You have 60 seconds to escape the maze
3. **Movement**: Use WASD or Arrow keys to move smoothly through the maze
4. **Power-Ups**: Collect special abilities to help your escape:
   - **Orange Dash (D)**: Temporarily doubles your movement speed
   - **Cyan Time Freeze (T)**: Pauses the countdown timer
5. **Strategy**: Use power-ups wisely to navigate complex maze sections or buy extra time
6. **Goal**: The red END cell in the bottom-right corner is your escape target
7. **Win Condition**: Reach the red goal cell → "You Escaped!" with time bonus
8. **Lose Condition**: Timer reaches 00:00 → "Game Over!" message appears
9. **Restart**: Press 'R' from any screen to generate a new maze with fresh power-ups

## Future Enhancements

Potential features for future development:
- **Additional Power-Ups**: Wall-breaking, teleportation, extra life
- **Multiple Difficulty Levels**: Different maze sizes, time limits, and power-up availability
- **Scoring System**: Points based on completion time and power-ups collected
- **Visual Effects**: Particle systems, screen shake, power-up trails
- **Audio**: Sound effects for movement, power-up collection, and background music
- **Progressive Gameplay**: Multiple levels with increasing difficulty
- **Leaderboards**: Local high score tracking and comparison