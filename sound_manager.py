import pygame
import math

class SoundManager:
    def __init__(self):
        """Initialize the sound manager with pygame mixer"""
        # Initialize mixer with appropriate settings
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
            self.sample_rate = 22050
            self.enabled = True
            
            # Create placeholder sound system (NumPy not available)
            self.sounds = {}
            self.create_placeholder_sounds()
        except pygame.error as e:
            print(f"Sound initialization failed: {e}")
            self.enabled = False
            self.sounds = {}
    
    def create_placeholder_sounds(self):
        """Create placeholder sounds since we can't generate procedural audio without NumPy"""
        try:
            # Create a very short silent sound as a placeholder
            # Using minimal raw audio data to create a silent sound
            silent_data = b'\x00\x00' * 100  # 100 samples of silence (stereo)
            silent_sound = pygame.mixer.Sound(buffer=silent_data)
            silent_sound.set_volume(0.0)  # Make it completely silent
            
            # Map all sound effects to silent placeholders
            sound_names = [
                'wall_hit', 'powerup_collect', 'dash_activate', 'freeze_activate',
                'victory', 'game_over', 'timer_warning', 'timer_critical', 
                'move', 'menu_action', 'trap_trigger'
            ]
            
            for name in sound_names:
                self.sounds[name] = silent_sound
            
            print(f"Placeholder sound system initialized ({len(self.sounds)} sounds)")
            print("Note: Procedural audio requires NumPy. Using silent placeholders.")
            
        except Exception as e:
            print(f"Error creating placeholder sounds: {e}")
            self.enabled = False
    

    
    def play_sound(self, sound_name, force=False):
        """
        Play a sound effect
        
        Args:
            sound_name: Name of the sound to play
            force: Play even if sounds are disabled
        """
        if not self.enabled and not force:
            return
        
        if sound_name in self.sounds:
            try:
                # Stop the sound if it's already playing (for rapid sounds)
                if sound_name in ['move', 'wall_hit']:
                    pygame.mixer.stop()
                
                self.sounds[sound_name].play()
            except Exception as e:
                print(f"Error playing sound {sound_name}: {e}")
    
    def play_timer_sound(self, remaining_time):
        """Play timer warning sounds based on remaining time"""
        if remaining_time <= 5 and remaining_time > 4.9:
            self.play_sound('timer_critical')
        elif remaining_time <= 10 and remaining_time > 9.9:
            self.play_sound('timer_warning')
    
    def stop_all_sounds(self):
        """Stop all currently playing sounds"""
        pygame.mixer.stop()
    
    def set_enabled(self, enabled):
        """Enable or disable sound effects"""
        self.enabled = enabled
        if not enabled:
            self.stop_all_sounds()
    
    def is_enabled(self):
        """Check if sound effects are enabled"""
        return self.enabled